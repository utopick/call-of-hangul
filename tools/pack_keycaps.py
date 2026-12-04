#!/usr/bin/env python3
"""Packs the keycap sprites the game uses into Call of Hangul's index.html (script#keys).

Source: a folder with US/ES/KR/JP-keycaps.png and .json (light/dark x up/down frame per physical key).
Only the keys the screen keyboard shows are kept: letters, both Shifts, Backspace, Tab, Enter, Space,
and per layout Ñ and ´ (ES), the - key (JP) and 한/영 (KR).

Usage: python3 tools/pack_keycaps.py SPRITES_DIR [index.html | out.json]
Needs Pillow.
"""
import base64, io, json, re, sys
from pathlib import Path
from PIL import Image

LAYOUTS = {"en": "US", "es": "ES", "ko": "KR", "ja": "JP"}
FRAMES = ["light-up", "light-down", "dark-up", "dark-down"]


def code_of(key, seen):
    """The browser KeyboardEvent.code (or game name) for a physical key, from its legend and position."""
    leg, y = key["legend"], key["boardY"]
    first = leg.split("|")[0].split("/")[0]
    if len(first) == 1 and first.isalpha() and first.isascii():
        return "Key" + first.upper()
    if first == "Ñ":
        return "Semicolon"
    if leg.startswith("´"):
        return "Quote"
    if leg.startswith("-/=") or (leg.startswith("-/_") and y == 38):
        return "Minus"
    if leg == "Shift":
        return "ShiftR" if "Shift" in seen else "Shift"
    if leg == "←" and y == 38:
        return "Back"
    if leg == "Tab":
        return "Tab"
    if leg == "Enter":
        return "Enter"
    if leg == "" and y == 150:
        return "Space"
    if leg == "한/영":
        return "HanYeong"
    return None


def main():
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / "index.html"
    items = []  # (layout, code, frame, image)
    for lang, name in LAYOUTS.items():
        meta = json.loads((src / f"{name}-keycaps.json").read_text(encoding="utf-8"))
        atlas = Image.open(src / meta["image"]).convert("RGBA")
        seen = set()
        for key in meta["keys"]:
            code = code_of(key, seen)
            if not code or code in seen:
                continue
            seen.add(code)
            for fr in FRAMES:
                f = key["frames"][fr]
                items.append((lang, code, fr, atlas.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))))
    # simple shelf packing
    width, x, y, row_h, placed = 1024, 0, 0, 0, {}
    for lang, code, fr, img in sorted(items, key=lambda t: -t[3].height):
        if x + img.width > width:
            x, y, row_h = 0, y + row_h + 1, 0
        placed.setdefault(lang, {}).setdefault(code, {})[fr] = [x, y, img.width, img.height]
        img.placed = (x, y)
        x += img.width + 1
        row_h = max(row_h, img.height)
    sheet = Image.new("RGBA", (width, y + row_h), (0, 0, 0, 0))
    for *_, img in items:
        sheet.paste(img, img.placed)
    bio = io.BytesIO()
    sheet.save(bio, "PNG", optimize=True)
    blob = json.dumps({"img": "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode(), "w": sheet.width, "h": sheet.height, "keys": placed}, separators=(",", ":"))
    print("keycaps:", len(blob) // 1024, "KB,", sum(len(v) for v in placed.values()), "keys")
    if out.suffix == ".json":
        out.write_text(blob, encoding="utf-8")
        return
    text = out.read_text(encoding="utf-8")
    new, n = re.subn(r'(<script id="keys" type="application/json">)(.*?)(</script>)', lambda m: m.group(1) + blob + m.group(3), text, flags=re.S)
    if n != 1:
        sys.exit("script#keys not found in " + str(out))
    out.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
