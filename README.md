![Call of Hangul](.github/banner.png)

# Call of Hangul · 한글의 부름

A typing game for learning languages. Monsters charge your castle, each carrying a word on its war banner; type the word and your archers shoot that runner down. Read the meaning in one language, type the word in another: **한국어, 日本語, Español and English**, in any pair.

**Play it:** [utopick.github.io/call-of-hangul](https://utopick.github.io/call-of-hangul/) · **Install it:** it is a web app (PWA). On Android, Chrome ▸ **Install app**; on iPhone, Safari ▸ Share ▸ **Add to Home Screen**; on a computer, the install icon in the address bar. Installed, it opens like an app and works offline.

**Manual:** [English](docs/MANUAL.md) · [Español](docs/MANUAL.es.md)

![The four castles in battle: the Korean fortress, the Spanish castillo, the English fortress and the Japanese castle](.github/readme/castles.png)

## What's inside

- **Four languages, twelve pairs.** 266 everyday words in 10 topics, 40 short sentences and 20 phrases, each in Korean, Japanese, Spanish and English. Add your own words for any pair.
- **Real typing, no IME needed.** Korean is typed jamo by jamo on the 두벌식 layout (the game composes the hangul), Japanese in romaji with the usual IME rules, Spanish with its accents and ñ.
- **Four castles**, picked by the language you read: a Joseon fortress against goblins and the nine-tailed fox, a Spanish castillo against trasgos and the Cuélebre, an English coastal fortress against pirates, a Japanese castle against barbarians. Each has its own monsters, archers, ground, music scale and market.
- **Three modes.** **Play**: waves, a market between them and a boss every five waves. **Practice**: one word at a time in big letters, and nothing ever reaches the wall. **Versus**: two players on two devices, joined by a 4-letter code, at random or among friends; every monster you defeat raises your rival's pressure.
- **A keyboard that teaches.** The screen keyboard uses the real layout of the language you type (KR 두벌식, ES ISO, JP JIS, US). The next key glows, and two translucent hover hands show which finger should press it.
- **Players and stats.** Each player keeps their own progress: keys per minute, longest streak, accuracy, words mastered, best waves per castle, a rank that grows with experience, and a session history.
- **Learns with you.** Words that get through come back more often. Each word you defeat is spoken by your device's offline voice.

![The four bosses: the nine-tailed fox, the Cuélebre, the Pirate Captain and the barbarian warlord](.github/readme/bosses.png)

## How to play, in short

1. Create a player (a name and a picture).
2. Pick **Meaning in** (what you read) and **I type** (what you write). The meaning language picks the castle; you can choose another.
3. Press **PLAY** or **PRACTICE**. Type the word on a monster's banner. Your first key picks the closest monster whose word starts with it; a wrong key breaks your streak.
4. Between waves, spend coins at the market on walls, defences, fire arrows (**Enter**) and a freeze (**Tab**).

Everything else, from Japanese romaji rules to how the stats are counted, is in the [manual](docs/MANUAL.md).

![Title screen, practice with the hover hands, the market, and a player's stats](.github/readme/screens.png)

![On a computer: the Japanese castle, with the Korean keyboard and the hover hands](.github/readme/desktop.png)

## No ads, no tracking

No ads, no cookies, no accounts. The game makes no network requests, except in **Versus**, which talks to the matchmaking server you enter in Settings. Through it, other players see only a three-word name you pick (such as Otter_Kettle_Daisy), your languages and the match itself; there is no chat, so nobody can write to anybody. Players and their stats are saved in your browser (IndexedDB) and never leave your device. Speech uses your device's offline voices only.

## Run it yourself

It is one self-contained `index.html`: no build, no dependencies. Open it directly, or serve the folder (`python3 -m http.server`) to get the offline install. `manifest.webmanifest`, `sw.js` and `icons/` make it a PWA.

The art lives inside `index.html` as packed atlases. The sources are in this repository:

- `art-src/<castle>/`: the castle sprite sheets (6 × 4 cells of 256 px on magenta), `art-src/gates/` the castle gates, `art-src/emblem.png` the logo, and `art-src/monsters.json` the monster list. Repack with `python3 tools/pack_sheets.py art-src`.
- `Retro-keyboard-sprites/`: the keycap atlases for the four layouts. Repack with `python3 tools/pack_keycaps.py Retro-keyboard-sprites`.

Both tools need Python 3 and Pillow. More in [docs/MAINTAINING.md](docs/MAINTAINING.md).

**Monster editor:** `editor.html` (desktop Chrome or Edge, serve the folder and open it) adds or replaces monsters for any castle and role, with their animations (run, idle, hit, die) picked frame by frame from any sprite sheet, including your own. The monsters are listed in `art-src/monsters.json`.

**Versus server:** matchmaking, the match relay, friends, blocks and the scoreboard come from versus-kit (a separate repository by utopick, shared with its other games). Its browser module is copied into `vendor/versus-kit.js` by versus-kit's `tools/sync.sh` (don't edit it here); the server and how to run it are described in that repository.

## Licence

MIT, see [LICENSE](LICENSE). Code, word lists and pixel art by utopick.
