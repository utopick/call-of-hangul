# Maintaining Call of Hangul

The whole game is `index.html`: HTML, CSS, JavaScript and data, no build, no dependencies, and no network requests except the matchmaking server the player enters in Settings. `vendor/versus-kit.js` is the one outside file: the versus-kit browser module, copied in by that repository's `tools/sync.sh` (don't edit it here; it is listed in `sw.js` so it works offline). `manifest.webmanifest`, `sw.js` (offline cache, network first) and `icons/` make it a PWA. GitHub Pages serves it from `main`, root.

## Inside index.html

| Block | What it holds |
|---|---|
| `<style>` | all styles: base, menus, the pixel UI, keycap sprites |
| `script#words` | the word list: `#topic` lines, then `한국어\|English\|Español\|日本語(よみ)` per entry. Notes in `[brackets]` are shown, not typed |
| `script#art` | the scenery, one atlas per castle (`ko`, `es`, `en`, `ja`): `{img, fr: {name: [x, y, w, h, anchorX, anchorY]}}`: archers, props, tiles, wall, tower, banner, poofs, `gate_0`…`gate_2` |
| `script#monsters` | the monsters, per castle: `{img, fr, list: [{id, role, name, n, fps, size, w, a: {idle\|hit\|die: {n, fps}}}]}` (run frames named `<id>_<n>`, the others `<id>.<animation>_<n>`) |
| `script#emblem` | the title logo as a PNG data URL |
| `script#keys` | keycap atlas: `{img, w, h, keys: {lang: {code: {"light-up": [x, y, w, h], …}}}}` |
| last `<script>` | the game |

The game script, in order: Hangul composition, the Japanese romaji and Latin typing engines, the matcher (units with alternative spellings, lazy completion), keyboard maps, word bank and custom words, profiles (IndexedDB), castle themes, monster drawings (used only if a sheet is missing), the sprite renderer, then versus (connection, pressure, its screens) and the enemy wall along the top with its gates (`topTh`, `drawTopWall`, `vsEmerge`: used in every battle, not only versus), then game logic, screens, keyboard, audio and voice.

Test hook: `window.COH` (game state, typing engine, `newRun`, `startWave`, …).

## Storage

IndexedDB database `call-of-hangul`, store `profiles`, one record per player: settings (`s`), word stats (`st`, keyed `wordId@lang`), custom words (`custom`, keyed by language pair such as `ko=en`), KPIs (`k`) and the last 100 sessions (`hist`). `localStorage`: `coh.vs.server` (the matchmaking server), `versuskit:coh:<player id>:<server>` (that player's online identity: a random id and secret, friends' real names and recent rivals, kept by versus-kit), `coh.current` (current player), and `coh.profiles` as a fallback where IndexedDB is unavailable. Loaded records are checked field by field (`vetProfile`); older single-player saves (`coh.v1`, `taja.v1`) become the first player.

## Versus

The game side is the block that starts with `/* ===== Versus` in the game script: `VS` is the connection and its screens, `G.vs` the running match. Matchmaking, the relay, names, friends, blocks and scores are versus-kit: `VS.kit` is a `VersusKit.create(...)` and every server event arrives in `vsEvent`. Its protocol and its safety rules are in that repository's `docs/PROTOCOL.md` and `docs/SAFETY.md`, and what Call of Hangul may send is its schema file `server/games/coh.js` there: the card (`pair`, `th`, `diff`) and the match messages below. Any other field or message is dropped by the server, so a new message needs a schema change there first.

| `k` | Sent | Fields |
|---|---|---|
| `s` | every 0.35 s | `w` wall %, `p` pressure, `n` kills, `c` combo, `m` keys/min |
| `hit` | a monster defeated | `a` pressure to add (5 to 45) |
| `over` | our wall fell | |

Rematch, leaving, results, Add friend and Block are versus-kit calls (`again`, `leave`, `result`, `addFriend`, `block`), not match messages. When the rival leaves mid-match, `vsBotStart` starts a stand-in from their last `s` message (kills per second, wall, pressure) and `vsBotTick` plays it: it sends us pressure at that pace, and its wall gives way faster under our pressure. Moving a versus player to another device is `showVsMove` (the code from `VS.kit.moveCode()`) on the old device and `showVsTake` / `vsTake` (`VS.kit.take(code)`) on the new one; versus-kit's `moved` event tells both sides. Random matches pair the same language pair (`S.from>S.to`) and show only the public name; code and friend matches show a friend's real name when this device has it.

Balance lives in `vsTick` (pressure fades 1.4 a second, level up every 40 s), `vsKill` (how much a kill pushes), `vsPressure` (full at 100, then back to 65 with an extra monster) and the two `G.vs` terms in `update` (spawn interval and how many monsters at once). Test: `tests/versus_e2e.py` starts the versus-kit server from `../versus-kit` with a throwaway database and plays code, friend and random matches between two browsers, with a rival leaving before and after 20 seconds and a block.

## Art

Sources live in the repo; the packed copies live in `index.html`.

- **Castle sheets**: `art-src/<castle>/sheet-a-units.png` and `sheet-b-boss-and-castle.png` (folders `joseon`, `spanish-castillo`, `english-coastal-fortress`, `japanese-castle`). 1536 × 1024, 6 × 4 cells of 256 px on magenta #FF00FF. Sheet A rows: basic, fast, heavy, spirit (6 frames each). Sheet B: boss (6 frames); archer idle/nock/draw/release, arrow, banner; tower, wall segment, 2 trees, rock, bush; grass tile, path tile, 4 poof frames.
- **Gates**: `art-src/gates/<castle>.png` (`ko es en ja`), three gate states side by side on magenta: open, half open, closed. Packed at a quarter size, 48 colours a frame. The doorway of each (where monsters show while walking out) is `GATE_HOLE` in the game script; measure it again if a gate is redrawn.
- **Emblem**: `art-src/emblem.png`, the title logo (transparent PNG), packed 160 px high into `script#emblem`.
- **Monsters**: `art-src/monsters.json` lists every monster: `castle`, `role` (`dokkaebi` runner, `ghost` spirit, `tiger` fast, `reaper` heavy, `boss`), `frames` as `[sheet, column, row]` cells of any PNG under `art-src/`, `fps`, `size` and `weight` (how often, 0 = never), and optional extra animations in `anims` (`idle` standing still, `hit` once per arrow, `die` once while falling; each `{frames, fps}`), plus each sheet's grid (`cell`, `offset`) and `pixel` size (source pixels per game pixel: 3 for the castle sheets). The game picks among a castle's monsters of a role by weight; every castle needs at least one appearing monster per role. Edit it with the **monster editor** (below) or by hand.

`python3 tools/pack_sheets.py art-src` rewrites `script#art`, `script#monsters` and `script#emblem` (full colour; `--small` packs 256-colour scenery atlases at a third of the size). Monsters are packed with an integer-only recipe (`pack_monster`: key magenta, crop all frames of every animation to their common box, so the feet stay put, average `pixel` × `pixel` blocks, alpha cut at 120) that `editor.html` repeats in JavaScript, so both give the same pixels.

### The monster editor

`editor.html` is a desktop tool for the repository (Chrome or Edge, not part of the game). Serve the repository (`python3 -m http.server`), open `http://localhost:8000/editor.html`, and press **Open folder** to pick the repository folder so it can save.

- The castle tabs list that castle's monsters by role; **+ New**, **Duplicate** and **Delete** add or remove them.
- Pick a sheet, set its grid (cell size, offset) and pixel size, and click cells to add frames: Shift-click takes the rest of the row, Alt-click removes a cell. **Import sheet…** adds your own PNG (magenta or transparent background), saved into `art-src/custom/`.
- **Animations**: every monster has Run (its walk, a loop); **+ Idle**, **+ Hit** and **+ Die** add the others, each with its own frames (from any sheet) and speed. The sheet and the frame strip edit the animation selected. Without an animation, the game uses Run (and fades a falling monster out).
- The right side sets the name, role, speed, size and how often, with a preview on the castle's grass next to the castle's own monster for that role.
- **Save** (⌘S) writes `monsters.json` and packs `script#monsters` into `index.html`; **Try in game** opens `index.html?monster=<id>`, where every enemy of that castle is that monster.

Test: `tests/editor_e2e.py` checks the editor's packing against the game and the Python packer pixel for pixel, makes and imports monsters through the interface, saves, and plays the result.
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
