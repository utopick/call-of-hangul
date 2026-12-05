"""The monster editor in a real browser: it opens, its JavaScript packer matches the game's monsters pixel for
pixel, a new monster can be made through the interface and saved, the Python packer gives the same pixels from the
saved monsters.json, and the game plays the saved index.html with the new monster.

Opening a folder needs a person at the file picker, so the test copies the project into the browser's private
storage (OPFS) and hands that folder to the editor (EDITOR.useDir), which uses the same file API.

Needs: the repository served (python3 -m http.server 8765 in it), Playwright for Python with Chrome or Chromium,
and Pillow. Run: python3 tests/editor_e2e.py   (BASE_URL changes the address)
"""
import asyncio, base64, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
BASE = os.environ.get("BASE_URL", "http://localhost:8765/")
CHROME = shutil.which("google-chrome") or shutil.which("chromium")

COMPARE = """async ([a, b]) => {
  // the same frames in two script#monsters blobs: frame boxes and every pixel
  const dec = async (u) => { const bm = await createImageBitmap(await (await fetch(u)).blob(), { colorSpaceConversion: "none", premultiplyAlpha: "none" });
    const c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext("2d"); g.drawImage(bm, 0, 0); return { w: bm.width, d: g.getImageData(0, 0, bm.width, bm.height).data }; };
  const out = { castles: 0, frames: 0, diffPx: 0, boxDiff: [] };
  for (const th of Object.keys(a)) {
    if (!b[th]) { out.boxDiff.push("missing " + th); continue; }
    out.castles++;
    const A = await dec(a[th].img), B = await dec(b[th].img);
    for (const [n, fa] of Object.entries(a[th].fr)) {
      const fb = b[th].fr[n];
      if (!fb || fa.join() !== fb.join()) { out.boxDiff.push(th + ":" + n + " " + fa + " / " + fb); continue; }
      out.frames++;
      for (let y = 0; y < fa[3]; y++) for (let x = 0; x < fa[2]; x++) {
        const i = ((fa[1] + y) * A.w + fa[0] + x) * 4, j = ((fb[1] + y) * B.w + fb[0] + x) * 4;
        if (A.d[i] !== B.d[j] || A.d[i + 1] !== B.d[j + 1] || A.d[i + 2] !== B.d[j + 2] || A.d[i + 3] !== B.d[j + 3]) out.diffPx++;
      }
    }
  }
  return out;
}"""

COPY_TO_OPFS = """async (files) => {
  const root = await navigator.storage.getDirectory();
  for await (const k of root.keys()) await root.removeEntry(k, { recursive: true });
  for (const f of files) {
    let h = root; const segs = f.split("/");
    for (const s of segs.slice(0, -1)) h = await h.getDirectoryHandle(s, { create: true });
    const w = await (await h.getFileHandle(segs.at(-1), { create: true })).createWritable();
    await w.write(await (await fetch(f)).blob()); await w.close();
  }
  return await window.EDITOR.useDir(root);
}"""

READ_OPFS = """async (path) => { let h = await navigator.storage.getDirectory(); const segs = path.split("/");
  for (const s of segs.slice(0, -1)) h = await h.getDirectoryHandle(s); return await (await (await h.getFileHandle(segs.at(-1))).getFile()).text(); }"""


async def saved(pg):
    """Waits until the editor has written everything (its status loses "unsaved" and "Packing")."""
    await pg.wait_for_timeout(300)
    await pg.wait_for_function("!/unsaved|Packing/.test(document.querySelector('#status').textContent)", timeout=60000)


def block(html, name):
    return json.loads(re.search(r'<script id="' + name + r'" type="application/json">(.*?)</script>', html, re.S).group(1))


async def main():
    errs = []
    data = json.loads((ROOT / "art-src/monsters.json").read_text())
    sheets = sorted({f[0] for m in data["monsters"] for f in m["frames"]})
    files = ["index.html", "art-src/monsters.json"] + ["art-src/" + s for s in sheets]
    game = block((ROOT / "index.html").read_text(), "monsters")
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--mute-audio"])
        pg = await b.new_page(viewport={"width": 1440, "height": 900})
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
        await pg.goto(BASE + "editor.html")
        await pg.wait_for_function("window.EDITOR && EDITOR.data && document.querySelectorAll('#mons button').length > 3", timeout=30000)
        print("monsters listed:", await pg.evaluate("document.querySelectorAll('#mons .list button, #mons > button').length"))

        # 1. the editor packs the built-in monsters exactly as the Python packer did for the game
        r = await pg.evaluate(COMPARE, [await pg.evaluate("EDITOR.packAll()"), game])
        print("editor vs game:", r); assert r["castles"] == 4 and r["frames"] >= 120 and r["diffPx"] == 0 and not r["boxDiff"], r

        # 2. a new Spanish runner made from the Korean sheet's first row, through the interface
        assert await pg.evaluate(COPY_TO_OPFS, files)
        await pg.click("#castles button:nth-child(2)")
        await pg.click("#mons h2:nth-of-type(1) button")
        await pg.select_option("#sheetSel", "joseon/sheet-a-units.png")
        await pg.click("#sheet", position={"x": 40, "y": 40}, modifiers=["Shift"])  # row 0 from column 0
        await pg.fill("#mname", "Test dokkaebi"); await pg.press("#mname", "Tab")
        await pg.eval_on_selector("#msize", "e => { e.value = 1.3; e.dispatchEvent(new Event('pointerdown')); e.dispatchEvent(new Event('input')); }")
        made = await pg.evaluate("(() => { const m = EDITOR.data.monsters.at(-1); return [m.id, m.castle, m.role, m.frames.length, m.size]; })()")
        print("made:", made); assert made[0] == "es-dokkaebi-1" and made[1] == "es" and made[3] == 6 and made[4] == 1.3, made
        # its Die animation: the heavy's row of the same sheet, 4 frames, 10 a second
        await pg.click("#anims button:nth-child(4)")  # + Die
        await pg.click("#sheet", position={"x": 40, "y": 300}); await pg.click("#sheet", position={"x": 170, "y": 300}); await pg.click("#sheet", position={"x": 300, "y": 300}); await pg.click("#sheet", position={"x": 430, "y": 300})
        await pg.eval_on_selector("#mfps", "e => { e.value = 10; e.dispatchEvent(new Event('pointerdown')); e.dispatchEvent(new Event('input')); }")
        die = await pg.evaluate("(() => { const m = EDITOR.data.monsters.at(-1); return [m.anims.die.frames.length, m.anims.die.fps, m.fps, m.anims.die.frames[0][2]]; })()")
        print("die animation:", die); assert die == [4, 10, 12, 2], die
        if os.environ.get("SHOT"): await pg.screenshot(path=os.environ["SHOT"])
        await pg.keyboard.press("Control+s"); await saved(pg)
        saved_json = await pg.evaluate(READ_OPFS, "art-src/monsters.json")
        saved_html = await pg.evaluate(READ_OPFS, "index.html")
        mons = block(saved_html, "monsters")
        new = [m for m in mons["es"]["list"] if m["id"] == "es-dokkaebi-1"]
        assert new and new[0].get("a") == {"die": {"n": 4, "fps": 10}}, new
        assert any(m["id"] == "es-dokkaebi-1" for m in json.loads(saved_json)["monsters"])

        # 2b. an imported pixel-art sheet (4 frames of 32 px, true size): cells and pixel size are guessed, it saves into art-src/custom/
        from PIL import Image, ImageDraw
        with tempfile.TemporaryDirectory() as tmp:
            im = Image.new("RGB", (128, 32), (255, 0, 255)); d = ImageDraw.Draw(im)
            for i in range(4): d.rectangle((i * 32 + 8, 6 + i, i * 32 + 22, 28), fill=(40 + i * 40, 160, 90)); d.rectangle((i * 32 + 12, 2 + i, i * 32 + 18, 8 + i), fill=(230, 200, 150))
            im.save(Path(tmp) / "My Blob Sheet.png")
            await pg.click("#mons h2:nth-of-type(2) button")
            await pg.set_input_files("#file", str(Path(tmp) / "My Blob Sheet.png")); await pg.wait_for_timeout(600)
        cfg = await pg.evaluate("[document.querySelector('#sheetSel').value, +document.querySelector('#cw').value, +document.querySelector('#px').value]")
        print("imported:", cfg); assert cfg == ["custom/my_blob_sheet.png", 32, 1], cfg
        await pg.click("#sheet", position={"x": 4, "y": 4}, modifiers=["Shift"])
        blob = await pg.evaluate("(() => { const m = EDITOR.data.monsters.at(-1); const f = EDITOR.packFrames(m); return [m.id, m.frames.length, f && f.run[0].w, f && f.run[0].h]; })()")
        print("blob:", blob); assert blob[0] == "es-ghost-1" and blob[1] == 4 and blob[2] == 15 and blob[3] == 27, blob
        await pg.keyboard.press("Control+s"); await saved(pg)
        saved_json = await pg.evaluate(READ_OPFS, "art-src/monsters.json")
        saved_html = await pg.evaluate(READ_OPFS, "index.html")
        sheet_png = await pg.evaluate("async () => (await (await (await (await (await navigator.storage.getDirectory()).getDirectoryHandle('art-src')).getDirectoryHandle('custom')).getFileHandle('my_blob_sheet.png')).getFile()).size")
        print("sheet saved:", sheet_png, "bytes"); assert sheet_png > 100
        mons = block(saved_html, "monsters")

        # 3. the Python packer, from the saved monsters.json, gives the same pixels
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            shutil.copytree(ROOT / "art-src", t / "art-src")
            (t / "art-src/custom").mkdir(exist_ok=True)
            b64 = await pg.evaluate("async () => { const f = await (await (await (await (await navigator.storage.getDirectory()).getDirectoryHandle('art-src')).getDirectoryHandle('custom')).getFileHandle('my_blob_sheet.png')).getFile(); const b = new Uint8Array(await f.arrayBuffer()); let s = ''; for (const x of b) s += String.fromCharCode(x); return btoa(s); }")
            (t / "art-src/custom/my_blob_sheet.png").write_bytes(base64.b64decode(b64))
            (t / "art-src/monsters.json").write_text(saved_json)
            (t / "index.html").write_text(saved_html)
            subprocess.run([sys.executable, str(ROOT / "tools/pack_sheets.py"), str(t / "art-src"), str(t / "index.html")], check=True, capture_output=True)
            py = block((t / "index.html").read_text(), "monsters")
        r = await pg.evaluate(COMPARE, [mons, py])
        print("editor vs python after the edits:", r); assert r["castles"] == 4 and r["frames"] == 134 and r["diffPx"] == 0 and not r["boxDiff"], r

        # 4. the game with the saved index.html: the new monster takes the field at the Spanish castle
        saved_path = ROOT / "_editor_test.html"
        saved_path.write_text(saved_html)
        try:
            gp = await b.new_page(viewport={"width": 390, "height": 844})
            gp.on("pageerror", lambda e: errs.append("game: " + str(e)))
            await gp.goto(BASE + "_editor_test.html?monster=es-dokkaebi-1"); await gp.wait_for_timeout(1200)
            await gp.fill("#npn", "T"); await gp.click("button[type=submit]"); await gp.wait_for_timeout(300)
            await gp.evaluate("COH.S.seenHelp=true;COH.S.from='en';COH.S.to='ko';COH.newRun(false)"); await gp.wait_for_timeout(4500)
            on = await gp.evaluate("COH.G.enemies.map(e => e.th + ':' + (e.mon && e.mon.id))")
            print("in the game:", on); assert on and all(x == "es:es-dokkaebi-1" for x in on), on
            # it falls: the die animation (4 frames at 10/s) keeps it on the field 0.4 s, then it is gone
            await gp.evaluate("(() => { const e = COH.G.enemies.find(x => !x.dying); e.dying = true; e.dieT = 0.15; COH.G.locked = null; window._e = e; })()")
            await gp.wait_for_timeout(250)
            mid = await gp.evaluate("[_e.dieT0 != null, _e.gone || false, COH.G.enemies.includes(_e)]")
            await gp.wait_for_timeout(600)
            end = await gp.evaluate("[_e.gone || false, COH.G.enemies.includes(_e)]")
            print("dying:", mid, "->", end); assert mid == [True, False, True] and end == [True, False], (mid, end)
            if os.environ.get("SHOT"): await gp.screenshot(path=os.environ["SHOT"].replace(".png", "-game.png"))
        finally:
            saved_path.unlink()
        print("ERR", errs); assert not errs, errs
        await b.close()

asyncio.run(main())
