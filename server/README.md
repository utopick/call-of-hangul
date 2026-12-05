# Call of Hangul versus server

The small program behind **⚔ VERSUS**. It gives one player a 4-letter code, pairs them with whoever types it, and passes the handshake that lets the two browsers talk directly (WebRTC). When a direct link can't be made (strict networks, some mobile carriers), it passes the match itself along instead, which is the job a TURN server would do. A match sends a few small messages a second, so that costs next to nothing.

It keeps nothing on disk and forgets a match when it ends. What goes through it: each player's name, picture, language pair, castle and difficulty, and the match messages. One file, `server.js`, with one dependency, [`ws`](https://github.com/websockets/ws).

## Run it with Docker

```sh
cd server
docker compose up -d --build
curl http://localhost:8787/health      # {"ok":true,"rooms":0}
```

It listens on port **8787**. Settings live in `compose.yaml`:

| Variable | Default | What it does |
|---|---|---|
| `ALLOWED_ORIGINS` | `https://utopick.github.io` | Pages allowed to connect, comma separated. Pages on `localhost` are always allowed; `*` allows any page. |
| `TRUST_PROXY` | `0` | Set to `1` behind a reverse proxy, so the limits count real addresses (`X-Forwarded-For`). |
| `STUN_URLS` | `stun:stun.cloudflare.com:3478` | Lets the two browsers find a direct path across the internet. Empty: direct links only inside one network, the relay for the rest. |
| `TURN_URL`, `TURN_USER`, `TURN_PASS` | empty | Optional: your own TURN server (such as coturn), handed to the browsers. Not needed, since this server relays. |
| `MAX_ROOMS` | `500` | Open codes and matches at once. |
| `MAX_CONN_PER_IP` | `8` | Sockets from one address. |
| `PORT` | `8787` | Port inside the container. |

## HTTPS: the part that matters

The game on GitHub Pages is served over **https**, and an https page may only open **wss://** (secure) sockets. So the server must be reached through HTTPS, with a certificate. On a home server, put it behind the reverse proxy you already use (Caddy, Traefik, Nginx Proxy Manager, a Cloudflare Tunnel…), forward a hostname such as `versus.example.com` to port 8787, and set `TRUST_PROXY: "1"`. WebSockets must be allowed through (Caddy and Traefik do it on their own).

With Caddy, the whole site block is:

```
versus.example.com {
    reverse_proxy coh-versus:8787
}
```

Then, in the game, both players enter `versus.example.com` as the server (the game adds `wss://`).

Without HTTPS it still works for a game opened over plain http: serve the game from a computer on your network (`python3 -m http.server` in the repo) and enter `ws://<server-ip>:8787`. Add that page's address (for example `http://192.168.1.20:8000`) to `ALLOWED_ORIGINS`.

## Limits and safety

- Codes use 31 letters and digits (no I, L, O, 0, 1), last 10 minutes unanswered, and work once.
- Joining is limited to 12 tries a minute per address, so codes can't be guessed in bulk.
- Messages are capped at 4 KB and 30 a second per socket; dead sockets are dropped after a minute.
- Pages from other sites are refused at the handshake (`ALLOWED_ORIGINS`).
- The container runs as the `node` user on a read-only filesystem, with no Linux capabilities.
- The game checks everything it receives from the other player, too.

## Without Docker

Node 18 or newer: `npm ci && npm start`. Tests: `npm test`.

## Protocol

JSON text messages over one WebSocket.

| From the game | Answer |
|---|---|
| `{t:"host", name, av, pair, th, diff}` | `{t:"code", code}` |
| `{t:"join", code, name, av, pair, th, diff}` | both players get `{t:"start", you: 0 or 1, rival: {name, av, pair, th, diff}, ice: [...], seed}` |
| `{t:"sig", d}` | passed to the other player (WebRTC offer, answer and candidates) |
| `{t:"r", d}` | passed to the other player (match messages, when the direct link is down) |
| `{t:"leave"}` | the other player gets `{t:"left", why}`, also when a socket closes |
| `{t:"ping"}` | `{t:"pong"}` |

Errors are `{t:"err", e}` with `e` one of `nocode`, `taken`, `expired`, `slow`, `full`, `busy`. The match messages themselves are described in [docs/MAINTAINING.md](../docs/MAINTAINING.md).
