#!/usr/bin/env python3
"""Packs castle sprite sheets into Call of Hangul's index.html (script#art).

Each castle has two 1536x1024 sheets on solid magenta, 6 x 4 cells of 256 px:
  A (units):  rows = basic, fast, heavy, spirit; 6 animation frames each.
  B (castle): row 1 boss (6 frames); row 2 archer idle/nock/draw/release, arrow, banner;
              row 3 tower, wall segment, tree, tree, rock, bush; row 4 grass tile, path tile, 4 poof frames.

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


def pack_castle(folder):
    a = Image.open(folder / "sheet-a-units.png").convert("RGB")
    b = Image.open(folder / "sheet-b-boss-and-castle.png").convert("RGB")
    pk = Packer()
    for row, role in enumerate(UNIT_ROWS):
        strip_row(a, row, 6, role, pk)
    strip_row(b, 0, 6, "boss", pk)
    strip_row(b, 1, 4, "archer", pk)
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
    atlas, placed = pk.build()
    bio = io.BytesIO()
    if SMALL:  # 255 colours + transparency: about a third of the size
        alpha = atlas.getchannel("A")
        pal = atlas.convert("RGB").quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        pal.putpalette(pal.getpalette()[:255 * 3] + [0, 0, 0])
        pal.paste(255, mask=alpha.point(lambda a: 255 if a < 128 else 0))
        pal.save(bio, "PNG", optimize=True, transparency=255)
    else:
        atlas.save(bio, "PNG", optimize=True)
    return {"img": "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode(), "fr": placed}


SMALL = False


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
            art[th] = pack_castle(folder)
            print(th, len(art[th]["img"]) // 1024, "KB")
    blob = json.dumps(art, separators=(",", ":"))
    if html.suffix == ".json":
        html.write_text(blob, encoding="utf-8")
        return print("wrote", html)
    text = html.read_text(encoding="utf-8")
    new, n = re.subn(r'(<script id="art" type="application/json">)(.*?)(</script>)', lambda m: m.group(1) + blob + m.group(3), text, flags=re.S)
    if n != 1:
        sys.exit("script#art not found in " + str(html))
    html.write_text(new, encoding="utf-8")
    print("wrote", html)


if __name__ == "__main__":
    main()
