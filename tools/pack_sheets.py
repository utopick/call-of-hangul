#!/usr/bin/env python3
"""Packs castle sprite sheets into Call of Hangul's index.html: the scenery into script#art,
the monsters (listed in SHEETS_DIR/monsters.json) into script#monsters.

Each castle has two 1536x1024 sheets on solid magenta, 6 x 4 cells of 256 px:
  A (units):  rows = basic, fast, heavy, spirit; 6 animation frames each.
  B (castle): row 1 boss (6 frames); row 2 archer idle/nock/draw/release, arrow, banner;
              row 3 tower, wall segment, tree, tree, rock, bush; row 4 grass tile, path tile, 4 poof frames.

Gates: SHEETS_DIR/gates/<castle>.png holds three gate states side by side on magenta (open, half open,
closed), packed as gate_0, gate_1, gate_2. SHEETS_DIR/emblem.png, the title logo, goes into script#emblem.

Monsters are data: art-src/monsters.json lists each one (castle, role, frames as [sheet, column, row]
cells of any PNG under SHEETS_DIR, fps, size, weight, and optional extra animations in "anims": idle, hit, die) and each sheet's grid and pixel size. editor.html
edits it and packs the monsters itself, with the same recipe as pack_monster() below, so the two agree
pixel for pixel. Without monsters.json, the castles' own unit rows are used.

Usage: python3 tools/pack_sheets.py SHEETS_DIR [index.html | out.json] [--small]
--small packs 256-colour atlases (about a third of the size); the default keeps full colour.
SHEETS_DIR holds one folder per castle (joseon, spanish-castillo, english-coastal-fortress, japanese-castle),
each with sheet-a-units.png and sheet-b-boss-and-castle.png. Missing castles keep the drawn fallback.
Needs Pillow.
"""
import base64, io, json, re, sys
from pathlib import Path
from PIL import Image

CASTLES = {"ko": "joseon", "es": "spanish-castillo", "en": "english-coastal-fortress", "ja": "japanese-castle"}
CELL = 256
# The sheets' own pixel blocks are about 3-4 px, so 1/3 keeps every drawn pixel. The game scales at draw time.
SCALE = 1 / 3
UNIT_ROWS = ["dokkaebi", "tiger", "reaper", "ghost"]


def key_magenta(img):
    """Magenta (and its pink fringe) becomes transparent."""
    img = img.convert("RGBA")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            if r > 150 and b > 150 and g < 110 and r - g > 70 and b - g > 70:
                px[x, y] = (0, 0, 0, 0)
    return img


def cell(sheet, col, row):
    return sheet.crop((col * CELL, row * CELL, (col + 1) * CELL, (row + 1) * CELL))


def shrink(img, scale):
    """Box-filter down on premultiplied colour, then cut alpha to 0/1 for hard pixel edges."""
    w, h = max(1, round(img.width * scale)), max(1, round(img.height * scale))
    small = img.resize((w, h), Image.BOX, reducing_gap=None)
    px = small.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 120 else (0, 0, 0, 0)
    return small


def outline(img):
    """A 1 px dark outline, so small sprites read against grass."""
    w, h = img.size
    out = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    out.paste(img, (1, 1))
    src = out.copy().load()
    px = out.load()
    for y in range(h + 2):
        for x in range(w + 2):
            if src[x, y][3]:
                continue
            if any(0 <= x + dx < w + 2 and 0 <= y + dy < h + 2 and src[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = (24, 16, 30, 255)
    return out


def union_box(frames):
    boxes = [f.getbbox() for f in frames if f.getbbox()]
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


class Packer:
    def __init__(self):
        self.items = []  # (name, image, ax, ay)

    def add(self, name, img, ax, ay):
        self.items.append((name, img, ax, ay))

    def build(self, width=1024):
        x = y = row_h = 0
        placed = {}
        for name, img, ax, ay in sorted(self.items, key=lambda t: -t[1].height):
            if x + img.width > width:
                x, y, row_h = 0, y + row_h + 1, 0
            placed[name] = (x, y, img.width, img.height, ax, ay)
            x += img.width + 1
            row_h = max(row_h, img.height)
        atlas = Image.new("RGBA", (width, y + row_h), (0, 0, 0, 0))
        for name, img, _, _ in self.items:
            p = placed[name]
            atlas.paste(img, (p[0], p[1]))
        return atlas, placed


def strip_row(sheet, row, n, name, pk):
    """One animation row: every frame cropped to the row's common box, so feet stay put between frames."""
    frames = [key_magenta(cell(sheet, c, row)) for c in range(n)]
    box = union_box(frames)
    for f, fr in enumerate(frames):
        img = shrink(fr.crop(box), SCALE)
        pk.add(f"{name}_{f}", img, img.width // 2, img.height - 1)


def single(sheet, col, row, name, pk, anchor="bottom"):
    img = key_magenta(cell(sheet, col, row))
    img = shrink(img.crop(img.getbbox()), SCALE)
    pk.add(name, img, img.width // 2, img.height - 1 if anchor == "bottom" else img.height // 2)


ROLES = ("dokkaebi", "ghost", "tiger", "reaper", "boss")


def rgba_bytes(img):
    img = img.convert("RGBA")
    return img.width, img.height, bytearray(img.tobytes())


def key_px(w, h, px):
    """The same magenta key as key_magenta, on raw RGBA bytes (editor.html does exactly this)."""
    for i in range(0, w * h * 4, 4):
        r, g, b = px[i], px[i + 1], px[i + 2]
        if r > 150 and b > 150 and g < 110 and r - g > 70 and b - g > 70:
            px[i] = px[i + 1] = px[i + 2] = px[i + 3] = 0


def bbox_px(w, h, px):
    x0, y0, x1, y1 = w, h, -1, -1
    for y in range(h):
        row = y * w * 4
        for x in range(w):
            if px[row + x * 4 + 3]:
                if x < x0: x0 = x
                if x > x1: x1 = x
                if y < y0: y0 = y
                y1 = y
    return None if x1 < 0 else (x0, y0, x1 + 1, y1 + 1)


def shrink_px(w, h, px, k):
    """k x k blocks to one pixel: colour averaged by alpha, alpha cut to 0 or 255 (kept when the block's
    average alpha is 120 or more). Integer arithmetic only, so editor.html gets the same pixels."""
    ow, oh = max(1, round(w / k)), max(1, round(h / k))
    out = bytearray(ow * oh * 4)
    for oy in range(oh):
        for ox in range(ow):
            sa = sr = sg = sb = n = 0
            for y in range(oy * k, min(h, oy * k + k)):
                for x in range(ox * k, min(w, ox * k + k)):
                    i = (y * w + x) * 4
                    a = px[i + 3]
                    n += 1; sa += a; sr += px[i] * a; sg += px[i + 1] * a; sb += px[i + 2] * a
            if n and sa >= 120 * n:
                o = (oy * ow + ox) * 4
                out[o] = (sr + sa // 2) // sa; out[o + 1] = (sg + sa // 2) // sa; out[o + 2] = (sb + sa // 2) // sa; out[o + 3] = 255
    return ow, oh, out


ANIMS = ("run", "idle", "hit", "die")  # run: walking; idle: standing (frozen, practice); hit: an arrow struck; die: falling


def vet_frames(fr):
    return isinstance(fr, list) and fr and all(isinstance(f, list) and len(f) == 3 and isinstance(f[0], str) and ".." not in f[0] and isinstance(f[1], int) and isinstance(f[2], int) for f in fr)


def anims_of(m):
    """[(animation, frames, fps)]: "run" is the monster's own frames and fps; the others are optional, in m["anims"]."""
    out = [("run", m["frames"], m.get("fps", 12))]
    extra = m.get("anims") if isinstance(m.get("anims"), dict) else {}
    for a in ANIMS[1:]:
        x = extra.get(a)
        if isinstance(x, dict) and vet_frames(x.get("frames")):
            out.append((a, x["frames"], x.get("fps", 12)))
    return out


def frame_name(mid, anim, i):
    return f"{mid}_{i}" if anim == "run" else f"{mid}.{anim}_{i}"


def cell_px(src, data, sheet, col, row, cache):
    """One grid cell of a sheet, keyed: (w, h, RGBA bytes), or None when the sheet is missing."""
    if sheet not in cache:
        path = src / sheet
        cache[sheet] = rgba_bytes(Image.open(path)) if path.exists() else None
        if cache[sheet] is None: print("  missing sheet", sheet)
    got = cache[sheet]
    if not got: return None
    cfg = data.get("sheets", {}).get(sheet, {})
    cw, ch = cfg.get("cell", [CELL, CELL]); ox, oy = cfg.get("offset", [0, 0])
    W, H, PX = got
    x0, y0 = ox + col * cw, oy + row * ch
    px = bytearray(cw * ch * 4)
    for y in range(ch):
        sy = y0 + y
        if 0 <= sy < H:
            for x in range(cw):
                sx = x0 + x
                if 0 <= sx < W:
                    i, o = (sy * W + sx) * 4, (y * cw + x) * 4
                    px[o:o + 4] = PX[i:i + 4]
    key_px(cw, ch, px)
    return cw, ch, px


def crop_px(w, h, px, x0, y0, bw, bh):
    """A bw x bh box of an image; where the box leaves the image, transparent."""
    out = bytearray(bw * bh * 4)
    for y in range(bh):
        sy = y0 + y
        if not 0 <= sy < h: continue
        a, b = max(0, x0), min(w, x0 + bw)
        if a < b:
            out[(y * bw + a - x0) * 4:(y * bw + b - x0) * 4] = px[(sy * w + a) * 4:(sy * w + b) * 4]
    return out


def pack_monster(src, data, m, pk, cache):
    """All of a monster's frames, every animation: each grid cell keyed, all cropped to one common box (the feet stay
    put across frames and animations), shrunk by the pixel size of the run's first sheet. editor.html does the same."""
    cells = []
    for anim, frames, _ in anims_of(m):
        for i, (sheet, col, row) in enumerate(frames):
            c = cell_px(src, data, sheet, col, row, cache)
            if c is None: return None
            cells.append((anim, i) + c)
    boxes = [b for b in (bbox_px(w, h, px) for _, _, w, h, px in cells) if b]
    if not boxes: return None
    bx0, by0, bx1, by1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
    bw, bh = bx1 - bx0, by1 - by0
    k = max(1, int(data.get("sheets", {}).get(m["frames"][0][0], {}).get("pixel", 3)))
    for anim, i, w, h, px in cells:
        ow, oh, out = shrink_px(bw, bh, crop_px(w, h, px, bx0, by0, bw, bh), k)
        pk.add(frame_name(m["id"], anim, i), Image.frombytes("RGBA", (ow, oh), bytes(out)), ow // 2, oh - 1)
    return True


def vet_monster(m):
    return isinstance(m, dict) and isinstance(m.get("id"), str) and m.get("castle") in CASTLES and m.get("role") in ROLES and vet_frames(m.get("frames"))


fps_ = lambda v: max(1, min(30, float(v)))


def encode(atlas):
    bio = io.BytesIO()
    if SMALL:  # 255 colours + transparency: about a third of the size
        alpha = atlas.getchannel("A")
        pal = atlas.convert("RGB").quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        pal.putpalette(pal.getpalette()[:255 * 3] + [0, 0, 0])
        pal.paste(255, mask=alpha.point(lambda a: 255 if a < 128 else 0))
        pal.save(bio, "PNG", optimize=True, transparency=255)
    else:
        atlas.save(bio, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode()


def default_monsters():
    mons = []
    for th, folder in CASTLES.items():
        a, b = f"{folder}/sheet-a-units.png", f"{folder}/sheet-b-boss-and-castle.png"
        for row, role in enumerate(UNIT_ROWS):
            mons.append({"id": f"{th}-{role}", "castle": th, "role": role, "frames": [[a, c, row] for c in range(6)], "fps": 7 if role == "ghost" else 12, "size": 1, "weight": 1})
        mons.append({"id": f"{th}-boss", "castle": th, "role": "boss", "frames": [[b, c, 0] for c in range(6)], "fps": 12, "size": 1, "weight": 1})
    return {"sheets": {}, "monsters": mons}


def pack_monsters(src):
    """script#monsters: per castle, one atlas with every monster's frames, and the list the game picks from."""
    path = src / "monsters.json"
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else default_monsters()
    out, cache = {}, {}
    for th in CASTLES:
        pk, lst = Packer(), []
        for m in data.get("monsters", []):
            if not vet_monster(m) or m["castle"] != th: continue
            if pack_monster(src, data, m, pk, cache):
                e = {"id": m["id"], "role": m["role"], "name": str(m.get("name", ""))[:40], "n": len(m["frames"]),
                     "fps": fps_(m.get("fps", 12)), "size": max(0.25, min(4, float(m.get("size", 1)))), "w": max(0, min(10, float(m.get("weight", 1))))}
                extra = {a: {"n": len(fr), "fps": fps_(f)} for a, fr, f in anims_of(m)[1:]}
                if extra: e["a"] = extra
                lst.append(e)
        if lst:
            atlas, placed = pk.build()
            out[th] = {"img": encode(atlas), "fr": placed, "list": lst}
            print(th, len(lst), "monsters,", len(out[th]["img"]) // 1024, "KB")
    return out


def pack_gate(path, pk):
    """Three equal cells (open, half open, closed), keyed, cropped to their common box, 4 source px to 1."""
    w, h, px = rgba_bytes(Image.open(path))
    cw = w // 3
    cells = []
    for i in range(3):
        c = bytearray(cw * h * 4)
        for y in range(h):
            a = (y * w + i * cw) * 4
            c[y * cw * 4:(y + 1) * cw * 4] = px[a:a + cw * 4]
        key_px(cw, h, c)
        cells.append(c)
    boxes = [b for b in (bbox_px(cw, h, c) for c in cells) if b]
    x0, y0, x1, y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
    bw, bh = x1 - x0, y1 - y0
    for i, c in enumerate(cells):
        crop = bytearray(bw * bh * 4)
        for y in range(bh):
            a = ((y0 + y) * cw + x0) * 4
            crop[y * bw * 4:(y + 1) * bw * 4] = c[a:a + bw * 4]
        ow, oh, out = shrink_px(bw, bh, crop, 4)
        img = Image.frombytes("RGBA", (ow, oh), bytes(out))
        # the painted gates carry thousands of colours that PNG packs badly: 48 per frame keeps the look at a third of the size
        rgb = img.convert("RGB").quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGBA")
        rgb.putalpha(img.getchannel("A"))
        pk.add(f"gate_{i}", rgb, ow // 2, oh - 1)


def pack_emblem(path):
    """The title logo, cropped and scaled to 160 px high (crisp on 2x screens at 80 px)."""
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.getbbox())
    im = im.resize((round(im.width * 160 / im.height), 160), Image.LANCZOS)
    bio = io.BytesIO()
    im.save(bio, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode()


def pack_castle(folder, gate=None):
    a = Image.open(folder / "sheet-a-units.png").convert("RGB")
    b = Image.open(folder / "sheet-b-boss-and-castle.png").convert("RGB")
    pk = Packer()
    strip_row(b, 1, 4, "archer", pk)  # the monsters are packed apart, see pack_monsters
    for i, n in enumerate(["arrow", "banner"]):
        single(b, 4 + i, 1, n, pk)
    for i, n in enumerate(["tower", "wall", "tree1", "tree2", "rock", "bush"]):
        single(b, i, 2, n, pk)
    for i, n in enumerate(["grass", "path"]):
        # tiles may not reach the cell edge: crop to the painted area, minus a 3 px border
        raw = cell(b, i, 3)
        bb = key_magenta(raw).getbbox() or (0, 0, CELL, CELL)
        tile = raw.crop((bb[0] + 3, bb[1] + 3, bb[2] - 3, bb[3] - 3)).convert("RGBA")
        tile = tile.resize((round(tile.width * SCALE), round(tile.height * SCALE)), Image.BOX)
        pk.add(n, tile, 0, 0)
    for f in range(4):
        single(b, 2 + f, 3, f"poof_{f}", pk, anchor="center")
    if gate and gate.exists():
        pack_gate(gate, pk)
    atlas, placed = pk.build()
    return {"img": encode(atlas), "fr": placed}


SMALL = False


def put_block(text, name, typ, body):
    """Replaces script#name, or adds it right after script#art."""
    tag = f'<script id="{name}" type="{typ}">'
    new, n = re.subn(r'(<script id="' + name + r'" type="[^"]*">)(.*?)(</script>)', lambda m: m.group(1) + body + m.group(3), text, flags=re.S)
    if n: return new
    i = text.index("</script>", text.index('<script id="art"')) + len("</script>")
    return text[:i] + "\n" + tag + body + "</script>" + text[i:]


def put_monsters(text, mons):
    """Replaces script#monsters, or adds it right after script#art."""
    tag = '<script id="monsters" type="application/json">'
    new, n = re.subn(r'(<script id="monsters" type="application/json">)(.*?)(</script>)', lambda m: m.group(1) + mons + m.group(3), text, flags=re.S)
    if n: return new
    i = text.index("</script>", text.index('<script id="art"')) + len("</script>")
    return text[:i] + "\n" + tag + mons + "</script>" + text[i:]


def main():
    global SMALL
    args = [a for a in sys.argv[1:] if a != "--small"]
    SMALL = len(args) != len(sys.argv) - 1
    src = Path(args[0])
    html = Path(args[1]) if len(args) > 1 else Path(__file__).resolve().parent.parent / "index.html"
    art = {}
    for th, name in CASTLES.items():
        folder = src / name
        if (folder / "sheet-a-units.png").exists() and (folder / "sheet-b-boss-and-castle.png").exists():
            art[th] = pack_castle(folder, src / "gates" / f"{th}.png")
            print(th, len(art[th]["img"]) // 1024, "KB")
    blob = json.dumps(art, separators=(",", ":"))
    mons = json.dumps(pack_monsters(src), separators=(",", ":"), ensure_ascii=False)
    if html.suffix == ".json":  # out.json gets the scenery, out.monsters.json the monsters
        html.write_text(blob, encoding="utf-8")
        html.with_suffix(".monsters.json").write_text(mons, encoding="utf-8")
        return print("wrote", html, "and", html.with_suffix(".monsters.json"))
    text = html.read_text(encoding="utf-8")
    new, n = re.subn(r'(<script id="art" type="application/json">)(.*?)(</script>)', lambda m: m.group(1) + blob + m.group(3), text, flags=re.S)
    if n != 1:
        sys.exit("script#art not found in " + str(html))
    new = put_monsters(new, mons)
    if (src / "emblem.png").exists():
        new = put_block(new, "emblem", "text/plain", pack_emblem(src / "emblem.png"))
    html.write_text(new, encoding="utf-8")
    print("wrote", html)


if __name__ == "__main__":
    main()
