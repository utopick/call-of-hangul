// Call of Hangul versus server: pairs two players with a short code, passes the WebRTC
// handshake between them, and relays the match itself when a direct link can't be made.
// One file, one dependency (ws). It keeps nothing on disk and forgets a match when it ends.
"use strict";
const http = require("http");
const { WebSocketServer } = require("ws");

const env = (k, d) => (process.env[k] === undefined ? d : process.env[k]);
const PORT = +env("PORT", 8787);
const ORIGINS = env("ALLOWED_ORIGINS", "https://utopick.github.io").split(",").map((s) => s.trim()).filter(Boolean);
const TRUST_PROXY = env("TRUST_PROXY", "0") === "1";
const STUN = env("STUN_URLS", "stun:stun.cloudflare.com:3478").split(",").map((s) => s.trim()).filter(Boolean);
const TURN = env("TURN_URL", ""), TURN_USER = env("TURN_USER", ""), TURN_PASS = env("TURN_PASS", "");
const MAX_ROOMS = +env("MAX_ROOMS", 500);
const PER_IP = +env("MAX_CONN_PER_IP", 8);
const WAIT_MS = 10 * 60 * 1000; // an unanswered code lives 10 minutes
const MAX_MSG = 4096;
const CODE_ABC = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"; // no I, L, O, 0, 1
const ICE = [...(STUN.length ? [{ urls: STUN }] : []), ...(TURN ? [{ urls: TURN.split(","), username: TURN_USER, credential: TURN_PASS }] : [])];

const rooms = new Map(); // code -> { a: ws, b: ws|null, made: ms }
const conns = new Map(); // ip -> open connections
const joins = new Map(); // ip -> [timestamps of join attempts]
const log = (...a) => console.log(new Date().toISOString(), ...a);

/** Origins allowed to open a socket: the list, any localhost page, or everything with "*". */
function originOK(o) {
  if (ORIGINS.includes("*")) return true;
  if (!o) return false;
  if (ORIGINS.includes(o)) return true;
  try { const u = new URL(o); return u.hostname === "localhost" || u.hostname === "127.0.0.1" || u.hostname === "[::1]"; } catch { return false; }
}
const ipOf = (req) => (TRUST_PROXY && req.headers["x-forwarded-for"] ? String(req.headers["x-forwarded-for"]).split(",")[0].trim() : req.socket.remoteAddress) || "?";
function newCode() {
  for (let n = 0; n < 50; n++) {
    let c = "";
    for (let i = 0; i < 4; i++) c += CODE_ABC[(Math.random() * CODE_ABC.length) | 0];
    if (!rooms.has(c)) return c;
  }
  return null;
}
/** What a player says about themselves, cut to size. The other side checks it again. */
function card(m) {
  const s = (v, n) => String(v == null ? "" : v).slice(0, n);
  return { name: s(m.name, 24), av: s(m.av, 8), pair: s(m.pair, 8), th: s(m.th, 4), diff: s(m.diff, 8) };
}
const send = (ws, m) => { if (ws && ws.readyState === 1) ws.send(JSON.stringify(m)); };
const other = (ws) => { const r = ws.room && rooms.get(ws.room); return r ? (r.a === ws ? r.b : r.a) : null; };
function leave(ws, why) {
  const code = ws.room;
  if (!code) return;
  ws.room = null;
  const r = rooms.get(code);
  if (!r) return;
  const o = r.a === ws ? r.b : r.a;
  rooms.delete(code);
  if (o) { o.room = null; send(o, { t: "left", why }); }
  log("room", code, "closed", why);
}

const server = http.createServer((req, res) => {
  if (req.url === "/health") { res.writeHead(200, { "content-type": "application/json" }); return res.end(JSON.stringify({ ok: true, rooms: rooms.size })); }
  res.writeHead(200, { "content-type": "text/plain" });
  res.end("Call of Hangul versus server. Open the game and enter this address in VERSUS.\n");
});
// Refused at the handshake, before a socket opens: pages from other sites, and too many sockets from one address.
const verifyClient = (info, done) => {
  if (!originOK(info.origin)) return done(false, 403, "Origin not allowed");
  if ((conns.get(ipOf(info.req)) || 0) >= PER_IP) return done(false, 429, "Too many connections");
  done(true);
};
const wss = new WebSocketServer({ server, maxPayload: MAX_MSG, verifyClient });

wss.on("connection", (ws, req) => {
  const ip = ipOf(req);
  conns.set(ip, (conns.get(ip) || 0) + 1);
  ws.alive = true; ws.room = null; ws.tokens = 60; ws.last = Date.now();
  ws.on("pong", () => { ws.alive = true; });
  ws.on("message", (raw, bin) => {
    const now = Date.now(); // token bucket: 30 messages a second, bursts of 60
    ws.tokens = Math.min(60, ws.tokens + ((now - ws.last) / 1000) * 30); ws.last = now;
    if (bin || --ws.tokens < 0) return;
    let m;
    try { m = JSON.parse(raw); } catch { return; }
    if (!m || typeof m !== "object") return;
    switch (m.t) {
      case "ping": return send(ws, { t: "pong" });
      case "host": {
        if (ws.room) return send(ws, { t: "err", e: "busy" });
        if (rooms.size >= MAX_ROOMS) return send(ws, { t: "err", e: "full" });
        const code = newCode();
        if (!code) return send(ws, { t: "err", e: "full" });
        ws.card = card(m); ws.room = code;
        rooms.set(code, { a: ws, b: null, made: now });
        log("room", code, "opened");
        return send(ws, { t: "code", code });
      }
      case "join": {
        if (ws.room) return send(ws, { t: "err", e: "busy" });
        const list = (joins.get(ip) || []).filter((t) => now - t < 60000);
        list.push(now); joins.set(ip, list);
        if (list.length > 12) return send(ws, { t: "err", e: "slow" }); // stops guessing codes
        const code = String(m.code || "").toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 4);
        const r = rooms.get(code);
        if (!r) return send(ws, { t: "err", e: "nocode" });
        if (r.b) return send(ws, { t: "err", e: "taken" });
        ws.card = card(m); ws.room = code; r.b = ws;
        const seed = (Math.random() * 2 ** 31) | 0;
        send(r.a, { t: "start", you: 0, rival: r.b.card, ice: ICE, seed });
        send(r.b, { t: "start", you: 1, rival: r.a.card, ice: ICE, seed });
        log("room", code, "paired");
        return;
      }
      case "sig": case "r": { // WebRTC handshake, and the match itself when it can't go direct
        const o = other(ws);
        if (o) send(o, { t: m.t, d: m.d });
        return;
      }
      case "leave": return leave(ws, "left");
    }
  });
  ws.on("close", () => {
    conns.set(ip, (conns.get(ip) || 1) - 1);
    if (conns.get(ip) <= 0) conns.delete(ip);
    leave(ws, "gone");
  });
  ws.on("error", () => {});
});

const sweep = setInterval(() => {
  for (const ws of wss.clients) { if (!ws.alive) { ws.terminate(); continue; } ws.alive = false; ws.ping(); }
  const now = Date.now();
  for (const [code, r] of rooms) if (!r.b && now - r.made > WAIT_MS) { send(r.a, { t: "err", e: "expired" }); leave(r.a, "expired"); }
  for (const [ip, list] of joins) if (!list.some((t) => now - t < 60000)) joins.delete(ip);
}, 30000);
wss.on("close", () => clearInterval(sweep));

if (require.main === module) {
  server.listen(PORT, () => log(`listening on ${PORT}; origins ${ORIGINS.join(" ")}; ice ${ICE.map((i) => [].concat(i.urls).join(" ")).join(" ") || "none (LAN only)"}`));
  const stop = () => { log("stopping"); wss.close(); server.close(() => process.exit(0)); setTimeout(() => process.exit(0), 2000).unref(); };
  process.on("SIGTERM", stop); process.on("SIGINT", stop);
}
module.exports = { server, wss, rooms };
