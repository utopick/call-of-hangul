"""Versus between two browsers through a local versus-kit server: the server setting, the three-word name picker,
a code match played to the end, Add friend on both sides with real names, a free-text message dropped by the server,
a rival who leaves before and after 20 seconds (the stand-in takes over; the win counts only after 20 s), the
friends list and an invitation, the scoreboard, moving a player to a third browser session with a transfer code (same
name, friends and score there; the old one is told), a random match, and a block that stops pairing.

Needs: Node 22.13 or newer, the versus-kit repository next to this one (or VERSUS_KIT=<folder>, with npm ci done in
its server/), and Playwright for Python (pip install playwright, then python3 -m playwright install chromium).
It starts its own copy of the game and of the server, with a throwaway database.
Run: python3 tests/versus_e2e.py      SHOTS=<folder> saves phone screenshots of the versus screens.
"""
import asyncio, functools, http.server, os, shutil, socket, subprocess, sys, tempfile, threading, time
from playwright.async_api import async_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.environ.get("VERSUS_KIT", os.path.join(os.path.dirname(REPO), "versus-kit"))
SHOTS = os.environ.get("SHOTS", "")
CHROME = shutil.which("google-chrome") or shutil.which("chromium")
BOT = """()=>{const C=COH,G=C.G;if(G.state!=="play")return 0;let n=0;
for(let i=0;i<6;i++){let e=G.locked&&!G.locked.dying?G.locked:G.enemies.filter(x=>!x.dying).sort((a,b)=>b.y-a.y)[0];if(!e)break;
const ch=C.nextCh(e.tgt,e.st);const k=C.keyFor(ch,e.lang);if(!k)break;C.press(C.tokOf(k.code,k.shift));n++;}return n}"""

def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]

async def until(pg, js, what, ms=8000):
    t = time.time()
    while time.time() - t < ms / 1000:
        if await pg.evaluate(js): return
        await pg.wait_for_timeout(100)
    raise AssertionError("timed out waiting for " + what)

async def shot(pg, name):
    if SHOTS:
        await pg.evaluate("document.querySelector('#toast').classList.remove('show')")
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(SHOTS, name + ".png"))

async def player(b, name, frm, to, errs, url):
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = await ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(name + ": " + str(e)))
    pg.on("console", lambda m: errs.append(name + " console: " + m.text) if m.type == "error" else None)
    await pg.goto(url); await pg.wait_for_timeout(1200)
    await pg.fill("#npn", name); await pg.click("button[type=submit]"); await pg.wait_for_timeout(400)
    await pg.evaluate(f"COH.S.seenHelp=true;COH.S.from='{frm}';COH.S.to='{to}';COH.S.theme='auto';COH.showTitle()")
    await pg.wait_for_timeout(300)
    return pg

async def tap2(pg, sel):
    """Buttons that ask to be tapped twice (block, remove friend)."""
    await pg.click(sel); await pg.click(sel)

async def play_until_over(A, B):
    """B types well while A's wall is knocked down: B must win."""
    for i in range(40):
        await B.evaluate(BOT)
        await A.wait_for_timeout(100)
    await A.evaluate("()=>{COH.G.wall=1}")
    for i in range(60):
        await A.evaluate("()=>{const G=COH.G;const e=G.enemies.find(x=>!x.dying);if(e)e.y=G.wallY}")
        await A.wait_for_timeout(100)
        if await A.evaluate("COH.G.state") == "over": break
    await until(A, "!!document.querySelector('#vsrec')", "A's end screen")
    await until(B, "!!document.querySelector('#vsrec')", "B's end screen")

async def run(srv, url):
    errs = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--mute-audio"])
        A = await player(b, "Ana", "en", "ko", errs, url)
        B = await player(b, "Bo", "es", "en", errs, url)
        fit = await A.evaluate("()=>{const o=document.querySelector('#ov');return [o.scrollHeight,o.clientHeight]}")
        print("title fit", fit)

        # no server yet: versus points to Settings, where the address goes
        await A.click("[data-act=versus]"); await A.wait_for_timeout(200)
        assert await A.locator("[data-act=vssettings]").count() == 1
        await A.click("[data-act=vssettings]")
        await A.fill("#vssrv", srv); await A.press("#vssrv", "Tab")
        await A.click("[data-act=versus]")  # Done goes back to versus
        await until(A, "!!document.querySelector('#vsw0')", "A's name picker")
        await shot(A, "1-name-picker")
        await A.select_option("#vsw0", "Otter"); await A.select_option("#vsw1", "Kettle"); await A.select_option("#vsw2", "Daisy")
        assert await A.text_content("#vsprev") == "Otter_Kettle_Daisy"
        await A.click("[data-act=vssavename]")
        await until(A, "!!document.querySelector('[data-act=vshost]')", "A's versus menu")
        await shot(A, "2-versus-menu")

        await B.evaluate(f"localStorage.setItem('coh.vs.server','{srv}')")
        await B.click("[data-act=versus]")
        await until(B, "!!document.querySelector('#vsw0')", "B's name picker")
        await B.select_option("#vsw0", "Otter"); await B.select_option("#vsw1", "Kettle"); await B.select_option("#vsw2", "Daisy")
        await B.click("[data-act=vssavename]"); await B.wait_for_timeout(400)
        print("taken:", await B.text_content("#vsst")); assert "already has that name" in await B.text_content("#vsst")
        await B.click("[data-act=vsroll]"); await B.click("[data-act=vssavename]")
        await until(B, "!!document.querySelector('[data-act=vshost]')", "B's versus menu")
        a_pub, b_pub = await A.evaluate("COH.VS.kit.name"), await B.evaluate("COH.VS.kit.name")
        print("public names", a_pub, b_pub)

        # ---- code match, played to the end: counted for both
        await A.click("[data-act=vshost]")
        await until(A, "!!document.querySelector('.vsbig')", "A's code")
        code = (await A.text_content(".vsbig")).strip(); print("code", code)
        await B.fill("#vscode", "zzzz"); await B.click("[data-act=vsjoin]"); await B.wait_for_timeout(500)
        print("wrong code:", await B.text_content("#vsst"))
        await B.fill("#vscode", code.lower()); await B.press("#vscode", "Enter")
        await until(A, "COH.G.state==='play'&&!!COH.G.vs", "A playing", 6000)
        await until(B, "COH.G.state==='play'&&!!COH.G.vs", "B playing", 6000)
        rb = await B.evaluate("COH.VS.rival")
        print("B sees", rb["name"], rb["av"]); assert rb["name"] == a_pub and "Ana" not in str(rb)
        # a modified client sends free text: the server drops the message, and the unknown field of a valid one
        await A.evaluate("()=>{COH.VS.kit.send({k:'chat',text:'hello, where do you live?'});COH.VS.kit.send({k:'s',w:99,p:1,n:1,c:0,m:9,text:'hi there'})}")
        await until(B, "COH.VS.kit.last.s&&COH.VS.kit.last.s.w===99", "B gets A's state")
        last = await B.evaluate("COH.VS.kit.last")
        print("B received", last); assert "chat" not in last and "text" not in last["s"]
        await play_until_over(A, B)
        ea, eb = await A.text_content("#ov h2"), await B.text_content("#ov h2")
        print("end A", ea, "| B", eb); assert "Defeat" in ea and "Victory" in eb
        await until(B, "document.querySelector('#vsrec').textContent.includes('Counted')", "B's win counted")

        # ---- Add friend, both sides: real names pass once, the server keeps none
        await A.click("[data-act=vsaddf]")
        await until(B, "COH.VS.fask", "B asked")
        print("B sees:", await B.text_content("#vsst"))
        await B.click("[data-act=vsaddf]")
        await until(A, "COH.VS.rival.name==='Bo'", "A sees Bo's real name")
        await until(B, "COH.VS.rival.name==='Ana'", "B sees Ana's real name")
        print("friends: A sees", await A.evaluate("COH.VS.rival.name"), "| B sees", await B.evaluate("COH.VS.rival.name"))

        # ---- rematch; A drops out at once: B plays on against the stand-in, and the win does not count
        await B.click("[data-act=vsagain]"); await A.wait_for_timeout(300)
        await A.click("[data-act=vsagain]")
        await until(A, "COH.G.state==='play'&&!!COH.G.vs", "rematch A", 6000)
        await until(B, "COH.G.state==='play'&&!!COH.G.vs", "rematch B", 6000)
        await A.evaluate("COH.VS.kit.ws.close()")
        await until(B, "!!COH.VS.bot", "B's stand-in")
        await B.evaluate("()=>{COH.G.wall=COH.G.wallMax;COH.VS.bot.w=0.01}")
        await until(B, "!!document.querySelector('#vsrec')&&document.querySelector('#vsrec').textContent.length>0", "B's record note")
        print("early leave:", await B.text_content("#ov .note"), "|", await B.text_content("#vsrec"))
        assert "Not counted" in await B.text_content("#vsrec")

        # ---- friends list with the real name; A comes back and invites B; B plays them from the menu
        await B.click("[data-act=versus]"); await B.click("[data-act=vsfriends]")
        await until(B, "!!document.querySelector('.vsfr')", "B's friends list")
        await A.evaluate("COH.showTitle()"); await A.click("[data-act=versus]")
        await until(A, "!!document.querySelector('[data-act=vsfriends]')", "A's menu again")
        await B.click("[data-act=versus]"); await B.click("[data-act=vsfriends]")
        await until(B, "document.querySelector('.vsfr')&&document.querySelector('.vsfr').textContent.includes('online')", "Ana online")
        print("B's friends:", " ".join((await B.text_content(".wbody")).split()))
        assert "Ana" in await B.text_content(".wbody")
        await shot(B, "3-friends")
        await B.click("[data-act=versus]")
        await A.click("[data-act=vsfriends]"); await until(A, "!!document.querySelector('.vsfr [data-act=vsfwait]')", "A's friend row")
        await A.click(".vsfr [data-act=vsfwait]")
        await until(B, "!!document.querySelector('[data-act=vsfwait][data-id]')", "B's invitation")
        print("B's invitation:", await B.text_content("[data-act=vsfwait][data-id]"))
        await B.click("[data-act=vsfwait][data-id]")
        await until(A, "COH.G.state==='play'&&!!COH.G.vs", "friend match A", 6000)
        await until(B, "COH.G.state==='play'&&!!COH.G.vs", "friend match B", 6000)
        assert await A.evaluate("COH.VS.mode") == "friend" and await A.evaluate("COH.VS.rival.name") == "Bo"
        # ---- past 20 seconds, A leaves: B beats the stand-in and the win counts
        for i in range(230):
            if i % 10 == 0: await A.evaluate("()=>{COH.G.wall=COH.G.wallMax}"); await B.evaluate("()=>{COH.G.wall=COH.G.wallMax}")
            await A.wait_for_timeout(100)
        print("played", round(await B.evaluate("COH.G.playTime")), "s, then A leaves")
        await A.keyboard.press("Escape"); await A.click("[data-act=vsquit]")
        await until(B, "!!COH.VS.bot", "B's stand-in")
        print("stand-in:", await B.evaluate("COH.VS.bot"))
        await B.evaluate("()=>{COH.VS.bot.w=0.01}")
        await until(B, "!!document.querySelector('#vsrec')&&document.querySelector('#vsrec').textContent.length>0", "B's record note")
        print("late leave:", await B.text_content("#vsrec")); assert "Counted" in await B.text_content("#vsrec")

        # ---- scoreboard: B won 2 (the full match and the late leave), A lost 2
        await B.click("[data-act=versus]"); await B.click("[data-act=vstop]")
        await until(B, "!!document.querySelector('.vstop td')", "scoreboard")
        board = " | ".join(await B.evaluate("[...document.querySelectorAll('.vstop tr')].map(r=>[...r.cells].slice(1).map(c=>c.textContent).join(' '))"))
        print("scoreboard:", board, "|", await B.text_content("#ov .note"))
        assert f"{b_pub} 2 0 2" in board and f"{a_pub} 0 2 2" in board
        await shot(B, "4-scoreboard")

        # ---- A moves to a new device (C, its own browser session): the same public name, friends and score; A is told
        C = await player(b, "Cy", "en", "ko", errs, url)
        await C.evaluate(f"localStorage.setItem('coh.vs.server','{srv}')")
        await C.click("[data-act=versus]")
        await until(C, "!!document.querySelector('[data-act=vstake]')", "C's name screen with the transfer button")
        await A.click("[data-act=versus]")
        await until(A, "!!document.querySelector('[data-act=vsmove]')", "A's menu")
        await A.click("[data-act=vsmove]")
        await until(A, "!!document.querySelector('.vsbig.long')", "A's transfer code")
        xcode = (await A.text_content(".vsbig")).strip(); print("transfer code", xcode)
        assert len(xcode) == 9 and xcode[4] == "-"
        await shot(A, "5-move-code")
        await C.click("[data-act=vstake]")
        await C.fill("#vsxcode", "ZZZZ-ZZZZ"); await C.click("[data-act=vstakego]")
        await until(C, "document.querySelector('#vsst').textContent.includes(\"doesn't work\")", "C's wrong-code note")
        await C.wait_for_timeout(300)
        assert await C.evaluate("COH.VS.view") == "take", "a wrong code stays on the code screen"
        await C.fill("#vsxcode", xcode.lower()); await C.press("#vsxcode", "Enter")
        await until(C, "!!document.querySelector('[data-act=vshost]')", "C's versus menu")
        print("C plays as", await C.evaluate("COH.VS.kit.name")); assert await C.evaluate("COH.VS.kit.name") == a_pub
        await until(A, "document.querySelector('#vsst')&&document.querySelector('#vsst').textContent.includes('moved')", "A told it moved")
        print("A sees:", await A.text_content("#vsst"))
        assert await A.evaluate("COH.VS.kit") is None
        await shot(C, "6-moved-here")
        await C.click("[data-act=vsfriends]")
        await until(C, "!!document.querySelector('.vsfr')", "C's friends list")
        print("C's friends:", " ".join((await C.text_content(".wbody")).split()))
        assert "Bo" in await C.text_content(".wbody"), "the friend's real name came along"
        await C.click("[data-act=versus]"); await C.click("[data-act=vstop]")
        await until(C, "!!document.querySelector('.vstop td')", "C's scoreboard")
        print("C's place:", await C.text_content("#ov .note")); assert "0 won, 2 lost" in await C.text_content("#ov .note")
        await C.click("[data-act=versus]")
        await A.close(); A = C

        # ---- random match (same language pair): public names only, even between friends
        await B.click("[data-act=versus]")
        await A.evaluate("COH.S.from='es';COH.S.to='en';COH.showTitle()"); await A.click("[data-act=versus]")
        await until(A, "!!document.querySelector('[data-act=vsrandom]')", "A's menu")
        await A.click("[data-act=vsrandom]"); await B.click("[data-act=vsrandom]")
        await until(A, "COH.G.state==='play'&&!!COH.G.vs", "random A", 6000)
        print("random: A sees", await A.evaluate("COH.VS.rival.name"), await A.evaluate("COH.VS.mode"))
        assert await A.evaluate("COH.VS.rival.name") == b_pub

        # ---- A blocks B mid-match: A leaves, and they are never paired again
        await A.keyboard.press("Escape"); await tap2(A, "[data-act=vsblock]")
        await until(B, "!!COH.VS.bot", "B's stand-in after the block")
        await B.evaluate("COH.vsQuit()")
        await A.click("[data-act=versus]"); await B.click("[data-act=versus]")
        await until(A, "!!document.querySelector('[data-act=vsrandom]')", "A's menu")
        await until(B, "!!document.querySelector('[data-act=vsrandom]')", "B's menu")
        await A.click("[data-act=vsrandom]"); await B.click("[data-act=vsrandom]")
        await A.wait_for_timeout(2500)
        assert await A.evaluate("COH.G.state") != "play" and await B.evaluate("COH.G.state") != "play", "blocked players were paired"
        print("random after block: not paired")
        await A.click("[data-act=versus]"); await B.click("[data-act=versus]")
        await A.click("[data-act=vshost]"); await until(A, "!!document.querySelector('.vsbig')", "A's code")
        code = (await A.text_content(".vsbig")).strip()
        await B.fill("#vscode", code); await B.click("[data-act=vsjoin]"); await B.wait_for_timeout(600)
        print("B joins A's code:", await B.text_content("#vsst")); assert "No match" in await B.text_content("#vsst")
        await A.click("[data-act=versus]"); await A.click("[data-act=vsfriends]")
        await until(A, "!!document.querySelector('[data-act=vsunblock]')", "A's blocked list")
        print("A's lists:", " ".join((await A.text_content(".wbody")).split()))
        assert "Bo" not in await A.text_content(".wbody"), "the friendship and the real name are gone"

        hist = await B.evaluate("COH.P.hist.map(h=>h.m+':'+h.w)")
        print("B history", hist); assert "versus:1" in hist  # matches without a key typed are not kept
        errs = [e for e in errs if "WebSocket" not in e]
        print("ERR", errs)
        assert not errs, errs
        await b.close()

def main():
    tmp = tempfile.mkdtemp(prefix="coh-vs-")
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=REPO))
    threading.Thread(target=web.serve_forever, daemon=True).start()
    port = free_port()
    # the first match is quick, so the minimum round is off here (both browsers share one address, which counts normally)
    env = dict(os.environ, PORT=str(port), DB_FILE=os.path.join(tmp, "versus.db"), NODE_NO_WARNINGS="1", MIN_ROUND_MS="0")
    srv = subprocess.Popen(["node", os.path.join(KIT, "server", "server.js")], env=env, stdout=subprocess.DEVNULL)
    try:
        time.sleep(0.8)
        asyncio.run(run(f"ws://localhost:{port}", f"http://127.0.0.1:{web.server_address[1]}/index.html"))
    finally:
        srv.terminate(); srv.wait(); web.shutdown(); shutil.rmtree(tmp, ignore_errors=True)
    print("ok")

if __name__ == "__main__": main()
