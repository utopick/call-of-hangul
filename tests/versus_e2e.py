"""A whole versus match between two browsers: code, wrong code, join, pressure, an extra monster,
a fallen wall, rematch, leaving, and the history entry.

Needs: the game served (python3 -m http.server 8765 in the repo), the server running on port 8787
(cd server && npm start, or docker compose up), and Playwright for Python with Chrome or Chromium.
Run: python3 tests/versus_e2e.py   (GAME_URL and VS_SERVER change the addresses)
"""
import asyncio, os, shutil
from playwright.async_api import async_playwright

URL = os.environ.get("GAME_URL", "http://localhost:8765/index.html")
SRV = os.environ.get("VS_SERVER", "localhost:8787")
CHROME = shutil.which("google-chrome") or shutil.which("chromium")
BOT = """(lang)=>{const C=COH,G=C.G;if(G.state!=="play")return 0;let n=0;
for(let i=0;i<6;i++){let e=G.locked&&!G.locked.dying?G.locked:G.enemies.filter(x=>!x.dying).sort((a,b)=>b.y-a.y)[0];if(!e)break;
const ch=C.nextCh(e.tgt,e.st);const k=C.keyFor(ch,e.lang);if(!k)break;C.press(C.tokOf(k.code,k.shift));n++;}return n}"""

async def player(b, name, frm, to, errs):
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = await ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(name + ": " + str(e)))
    pg.on("console", lambda m: errs.append(name + " console: " + m.text) if m.type == "error" else None)
    await pg.goto(URL); await pg.wait_for_timeout(1200)
    await pg.fill("#npn", name); await pg.click("button[type=submit]"); await pg.wait_for_timeout(400)
    await pg.evaluate(f"COH.S.seenHelp=true;COH.S.from='{frm}';COH.S.to='{to}';COH.S.theme='auto';COH.showTitle()")
    await pg.wait_for_timeout(300)
    return pg

async def main():
    errs = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--mute-audio"])
        A = await player(b, "Ana", "en", "ko", errs)
        B = await player(b, "Bo", "es", "en", errs)
        # the title screen still fits without scrolling
        fit = await A.evaluate("()=>{const o=document.querySelector('#ov');return [o.scrollHeight,o.clientHeight]}")
        print("title fit", fit)
        await A.click("[data-act=versus]"); await A.wait_for_timeout(200)
        await A.fill("#vssrv", SRV); await A.click("[data-act=vshost]"); await A.wait_for_timeout(700)
        code = (await A.text_content(".vsbig")).strip(); print("code", code)
        await B.click("[data-act=versus]"); await B.fill("#vssrv", SRV)
        # a wrong code first
        await B.fill("#vscode", "zzzz"); await B.click("[data-act=vsjoin]"); await B.wait_for_timeout(600)
        print("wrong code:", await B.text_content("#vsst"))
        await B.fill("#vscode", code.lower()); await B.press("#vscode", "Enter"); await B.wait_for_timeout(900)
        await A.wait_for_timeout(2600)
        print("states", await A.evaluate("[COH.G.state, !!COH.G.vs, COH.VS.link]"), await B.evaluate("[COH.G.state, !!COH.G.vs, COH.VS.link]"))
        # B plays well, A doesn't type: A's pressure must climb and extra monsters must reach A
        maxp = 0
        for i in range(160):
            await B.evaluate(BOT, "en")
            if i % 3 == 0: await A.evaluate("()=>{COH.G.wall=COH.G.wallMax}")  # keep A alive for the test
            await A.wait_for_timeout(100)
            maxp = max(maxp, await A.evaluate("COH.G.vs?COH.G.vs.p:0"))
        info = await A.evaluate("({p:COH.G.vs.p,got:COH.G.vs.got,sent:COH.G.enemies.filter(e=>e.sent).length,rv:COH.VS.rv&&COH.VS.rv.n,lvl:COH.G.wave,alive:COH.G.enemies.length})")
        assert maxp > 10, maxp
        print("A max pressure", round(maxp), info, "B kills", await B.evaluate("COH.G.vs.kills"))
        print("links", await A.evaluate("COH.VS.link"), await B.evaluate("COH.VS.link"))
        # full pressure: three strong hits send A an extra, red-marked monster
        for i in range(3): await B.evaluate("COH.vsSend({k:'hit',a:40})")
        await A.wait_for_timeout(400)
        full = await A.evaluate("({p:Math.round(COH.G.vs.p),got:COH.G.vs.got,sent:COH.G.enemies.filter(e=>e.sent).length})")
        print("after full pressure", full); assert full["got"] >= 2 and full["sent"] >= 1
        # A's wall falls: B wins
        await A.evaluate("()=>{const G=COH.G;G.wall=1;let e=G.enemies.find(x=>!x.dying);if(!e){COH.G.spawnT=0}}")
        for i in range(40):
            await A.evaluate("()=>{const G=COH.G;const e=G.enemies.find(x=>!x.dying);if(e)e.y=G.wallY}")
            await A.wait_for_timeout(100)
            if await A.evaluate("COH.G.state") == "over": break
        await A.wait_for_timeout(1300)
        ea, eb = await A.text_content("#ov h2"), await B.text_content("#ov h2")
        print("end A", ea, "| B", eb); assert "Defeat" in ea and "Victory" in eb
        # rematch from both sides
        await B.click("[data-act=vsagain]"); await A.wait_for_timeout(400)
        print("A sees:", await A.text_content("#vsst"))
        await A.click("[data-act=vsagain]"); await A.wait_for_timeout(3400)
        print("rematch states", await A.evaluate("[COH.G.state,!!COH.G.vs]"), await B.evaluate("[COH.G.state,!!COH.G.vs]"))
        # B leaves mid-match through the menu: A wins by forfeit
        await B.keyboard.press("Escape"); await B.wait_for_timeout(200)
        await B.click("[data-act=vsquit]"); await A.wait_for_timeout(1500)
        print("after quit A:", await A.text_content("#ov h2"), await A.text_content("#ov .note"), "| B state", await B.evaluate("COH.G.state"))
        hist = await A.evaluate("COH.P.hist.map(h=>h.m+':'+h.w)")
        print("A history", hist)
        assert "versus:1" in await B.evaluate("COH.P.hist.map(h=>h.m+':'+h.w)")
        await A.reload(); await A.wait_for_timeout(1200)
        print("B history", await B.evaluate("COH.P.hist.map(h=>h.m+':'+h.w)"))
        print("A history after reload", await A.evaluate("COH.P.hist.map(h=>h.m+':'+h.w)"))
        print("ERR", errs)
        assert not errs, errs
        await b.close()

if __name__ == "__main__": asyncio.run(main())
