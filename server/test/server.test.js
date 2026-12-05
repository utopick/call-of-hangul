// Run with: npm test (inside server/)
"use strict";
process.env.ALLOWED_ORIGINS = "https://utopick.github.io";
const test = require("node:test");
const assert = require("node:assert");
const WebSocket = require("ws");
const { server, wss } = require("../server.js");

let url;
test.before(() => new Promise((ok) => server.listen(0, () => { url = `ws://127.0.0.1:${server.address().port}`; ok(); })));
test.after(() => { for (const c of wss.clients) c.terminate(); wss.close(); server.close(); });

/** A client that queues what it receives, so a test can wait for the next message of a kind. */
function client(origin = "https://utopick.github.io") {
  const ws = new WebSocket(url, { origin }), box = [], waiters = [];
  ws.on("message", (d) => { const m = JSON.parse(d); const i = waiters.findIndex((w) => w.t === m.t); if (i >= 0) waiters.splice(i, 1)[0].ok(m); else box.push(m); });
  ws.next = (t) => new Promise((ok, no) => {
    const i = box.findIndex((m) => m.t === t);
    if (i >= 0) return ok(box.splice(i, 1)[0]);
    waiters.push({ t, ok }); setTimeout(() => no(new Error("no " + t)), 2000);
  });
  ws.say = (m) => ws.send(JSON.stringify(m));
  ws.ready = new Promise((ok, no) => { ws.on("open", ok); ws.on("close", (c) => no(new Error("closed " + c))); ws.on("error", (e) => no(e)); });
  return ws;
}

test("two players pair with a code and talk through the relay", async () => {
  const a = client(), b = client();
  await Promise.all([a.ready, b.ready]);
  a.say({ t: "host", name: "Ana", av: "🐯", pair: "en>ko", th: "en" });
  const { code } = await a.next("code");
  assert.match(code, /^[A-Z2-9]{4}$/);
  b.say({ t: "join", code: code.toLowerCase(), name: "Bo".repeat(40), pair: "es>ja", th: "es" });
  const [sa, sb] = await Promise.all([a.next("start"), b.next("start")]);
  assert.equal(sa.you, 0); assert.equal(sb.you, 1); assert.equal(sa.seed, sb.seed);
  assert.equal(sa.rival.name.length, 24, "names are cut to 24 characters");
  assert.equal(sb.rival.name, "Ana");
  assert.ok(Array.isArray(sa.ice) && sa.ice.length >= 1);
  b.say({ t: "r", d: { k: "hit", a: 7 } });
  assert.deepEqual((await a.next("r")).d, { k: "hit", a: 7 });
  a.say({ t: "sig", d: { sdp: "x" } });
  assert.deepEqual((await b.next("sig")).d, { sdp: "x" });
  a.close();
  assert.equal((await b.next("left")).why, "gone");
  b.close();
});

test("a wrong code, a taken code and a foreign origin are refused", async () => {
  const a = client(), b = client(), c = client();
  await Promise.all([a.ready, b.ready, c.ready]);
  c.say({ t: "join", code: "ZZZZ" });
  assert.equal((await c.next("err")).e, "nocode");
  a.say({ t: "host", name: "A" });
  const { code } = await a.next("code");
  b.say({ t: "join", code, name: "B" });
  await b.next("start");
  c.say({ t: "join", code, name: "C" });
  assert.equal((await c.next("err")).e, "taken");
  [a, b, c].forEach((w) => w.close());
  const x = client("https://evil.example");
  await assert.rejects(x.ready, /403/);
  const lh = client("http://localhost:8765");
  await lh.ready; lh.close();
});

test("guessing codes is slowed down", async () => {
  const g = client();
  await g.ready;
  let slow = false;
  for (let i = 0; i < 14; i++) { g.say({ t: "join", code: "QQQ" + i }); if ((await g.next("err")).e === "slow") slow = true; }
  assert.ok(slow);
  g.close();
});
