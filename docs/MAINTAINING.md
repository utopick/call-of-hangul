# Maintaining Call of Hangul

The whole game is `index.html`: HTML, CSS, JavaScript and data, no build, no dependencies, and no network requests except the versus server the player enters. `manifest.webmanifest`, `sw.js` (offline cache, network first) and `icons/` make it a PWA. GitHub Pages serves it from `main`, root.

## Inside index.html

| Block | What it holds |
|---|---|
| `<style>` | all styles: base, menus, the pixel UI, keycap sprites |
| `script#words` | the word list: `#topic` lines, then `한국어\|English\|Español\|日本語(よみ)` per entry. Notes in `[brackets]` are shown, not typed |
| `script#art` | one atlas per castle (`ko`, `es`, `en`, `ja`): `{img, fr: {name: [x, y, w, h, anchorX, anchorY]}}` |
| `script#keys` | keycap atlas: `{img, w, h, keys: {lang: {code: {"light-up": [x, y, w, h], …}}}}` |
| last `<script>` | the game |

The game script, in order: Hangul composition, the Japanese romaji and Latin typing engines, the matcher (units with alternative spellings, lazy completion), keyboard maps, word bank and custom words, profiles (IndexedDB), castle themes, monster drawings (used only if a sheet is missing), the sprite renderer, then versus (connection, pressure, its screens) and the enemy wall along the top with its gates (`topTh`, `drawTopWall`, `vsEmerge`: used in every battle, not only versus), then game logic, screens, keyboard, audio and voice.

Test hook: `window.COH` (game state, typing engine, `newRun`, `startWave`, …).

## Storage

IndexedDB database `call-of-hangul`, store `profiles`, one record per player: settings (`s`), word stats (`st`, keyed `wordId@lang`), custom words (`custom`, keyed by language pair such as `ko=en`), KPIs (`k`) and the last 100 sessions (`hist`). `localStorage`: `coh.vs.server` (the last versus server address), `coh.current` (current player), and `coh.profiles` as a fallback where IndexedDB is unavailable. Loaded records are checked field by field (`vetProfile`); older single-player saves (`coh.v1`, `taja.v1`) become the first player.

## Versus

The game side is the block that starts with `/* ===== Versus` in the game script: `VS` is the connection, `G.vs` the running match. The server is `server/` (see its README); it pairs two players with a code and passes WebRTC handshakes (`sig`), and relays game messages (`r`) when the direct data channel doesn't open. Game messages, the same on either path, are small JSON objects with a `k`:

| `k` | Sent | Fields |
|---|---|---|
| `s` | every 0.35 s | `w` wall %, `p` pressure, `n` kills, `c` combo, `m` keys/min, `f` up to 16 monsters as `[x‰, y‰ toward the wall, type, sent]` (not drawn at the moment: kept for a future view of the rival's field) |
| `hit` | a monster defeated | `a` pressure to add (5 to 45) |
| `over` | our wall fell | |
| `bye` | we left the match | |
| `again` | rematch pressed | |

Everything received is checked (`vetCard`, `vetIce`, `vsGame`): it comes from another device. Balance lives in `vsTick` (pressure fades 1.4 a second, level up every 40 s), `vsKill` (how much a kill pushes), `vsPressure` (full at 100, then back to 65 with an extra monster) and the two `G.vs` terms in `update` (spawn interval and how many monsters at once). Test: `tests/versus_e2e.py` plays a whole match between two browsers.

## Art

Sources live in the repo; the packed copies live in `index.html`.

- **Castle sheets**: `art-src/<castle>/sheet-a-units.png` and `sheet-b-boss-and-castle.png` (folders `joseon`, `spanish-castillo`, `english-coastal-fortress`, `japanese-castle`). 1536 × 1024, 6 × 4 cells of 256 px on magenta #FF00FF. Sheet A rows: basic, fast, heavy, spirit (6 frames each). Sheet B: boss (6 frames); archer idle/nock/draw/release, arrow, banner; tower, wall segment, 2 trees, rock, bush; grass tile, path tile, 4 poof frames.
  `python3 tools/pack_sheets.py art-src` rewrites `script#art` (full colour; `--small` packs 256-colour atlases at a third of the size).
- **Keycaps**: `Retro-keyboard-sprites/` (US, ES, KR, JP atlases and JSON maps, light and dark, up and down frames).
  `python3 tools/pack_keycaps.py Retro-keyboard-sprites` rewrites `script#keys` with only the keys the game uses.

Both tools need Python 3 and Pillow.

## Words

Add or edit entries in `script#words`. Every entry needs all four languages; Japanese as `漢字(かな)` or kana alone. Questions may carry punctuation (`¿Dónde está el baño?`); it is shown and skipped when typing. Topics: `numbers people food places things nature body time verbs adj sentences phrases` (`phrases` go to bosses).

## Checking a change

Serve the folder (`python3 -m http.server`) and open it at 390 × 844 and on a desktop. The browser console must stay clean. A quick check from the console: every word in every language must be typeable by following its own hints:

```js
for (const w of COH.BANK()) for (const l of ["ko", "ja", "es", "en"]) {
  if (!w.f[l]) continue;
  const t = COH.target(w, l), st = { u: 0, buf: "" };
  for (let k = 0; !COH.isDone(t, st) && k < 200; k++) if (!COH.feed(t, st, COH.nextCh(t, st))) { console.log("stuck", l, w.id); break; }
}
```

(Run it after creating a player: the word bank loads with the player.)
