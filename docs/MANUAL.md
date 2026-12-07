# Call of Hangul · Manual

[Español](MANUAL.es.md) · [Back to the README](../README.md)

1. [Getting started](#getting-started)
2. [The title screen](#the-title-screen)
3. [Battle](#battle)
4. [Practice](#practice)
5. [Typing each language](#typing-each-language)
6. [The castles](#the-castles)
7. [The market](#the-market)
8. [The keyboard and the hover hands](#the-keyboard-and-the-hover-hands)
9. [Players, stats and ranks](#players-stats-and-ranks)
10. [The word book and your own words](#the-word-book-and-your-own-words)
11. [Settings](#settings)
12. [Keys at a glance](#keys-at-a-glance)
13. [Troubleshooting](#troubleshooting)

## Getting started

Open the game and create a **player**: type a name and pick a picture. Each player keeps their own settings, word progress, own words and stats on this device. You can add more players, switch between them, and edit a player's name and picture later from **Stats**.

The game works on phones, tablets and computers. On a phone you type on the screen keyboard; on a computer, use your real keyboard (the screen keyboard stays as a map, or you can hide it in Settings).

## The title screen

- **Meaning** is the language you read; **I type** is the language you write. Any pair of 한국어, 日本語, Español and English works. **⇅** swaps them.
- **Both ways** sometimes swaps the direction, enemy by enemy.
- **Recall** hides the word to type until the enemy is halfway down the field: you have to remember it from its meaning.
- **Words / Sentences / Both** chooses what the enemies carry. In *Both*, longer sentences appear as the waves get harder.
- **Calm / Normal / Hard** sets how fast enemies walk and how hard they hit the wall.
- **Castle**: *Auto* picks the castle of the meaning language; you can also pick one.
- **PLAY** starts the defence; **PRACTICE** starts the calm mode; **VERSUS** plays against someone on another device.
- Along the bottom: the **Words** book, **Settings**, **Help**, **Players** and, on computers, **Full screen**.

## Battle

Monsters march out of the gates of the enemy castle across the top of the field and run toward your wall, each holding a war banner with a word. The enemy castle is the one of the language you type (your own castle, at the bottom, is the one of the language you read); in versus it is your rival's. The small line on the banner is the meaning; the big line is what you type.

- **Pick a target by typing.** Your first key locks onto the closest monster whose word starts with that key. Gold corner brackets mark the target, and your archers aim at it. Its word also appears big on a banner at the top of the field, so you can follow what you type without hunting for the monster.
- **Every correct key** fires an arrow. **A wrong key** breaks your streak and makes the target flash red. **Backspace** or **Esc** lets go of the target.
- **Finishing a word** defeats the monster (some carry two words, the boss several). You hear the word spoken, and you earn coins: more for long words and long streaks.
- **If a monster reaches the wall**, the wall loses strength and that word is marked to come back more often. When the wall falls, the run ends.
- **Waves** grow longer and faster, and words get longer. Every fifth wave ends with a **boss**.
- Every **6 perfect words** (typed with no mistakes) give you a free volley of fire arrows.

Monsters come in five kinds in every castle: a **basic** runner, a **fast** beast that pounces, a **spirit** that floats and sways, a **heavy** one carrying two words, and the **boss**.

## Practice

The calm mode. One word or sentence at a time appears in big letters in the top half of the field, with a monster standing under it. Nothing walks, nothing reaches the wall, there is no timer.

- **Enter** (⏭ on the screen keyboard) skips the word and shows the answer; skipped words come back more often.
- **Tab** (🔊) says the word aloud.
- **Pause** (Esc or ⏸) ▸ **End session** shows your results: words, accuracy, keys per minute, best streak, and the words you typed or skipped.

## Versus

Two players, two devices, two castles. Each of you defends your own castle in your own languages: one can type Korean while the other types Spanish.

- **Pressure** 🔥. Every monster you defeat raises your rival's pressure, and theirs raises yours. Under pressure, monsters come faster and more of them run at once; a red glow at the top of the field shows it. Long words, bosses, words typed without a mistake and streaks of 10 or more push harder. Pressure fades slowly by itself.
- **Full pressure** sends an extra monster, tinted red and marked with the rival's name, at the wall of the player under pressure.
- **Your rival's wall** runs across the top of the field, drawn in their castle's style. Monsters march out of its gates, and it cracks as your rival's castle takes hits. The plaque on it shows their name, how many monsters they defeated ☠, their wall (green bar) and their pressure (orange bar). The HUD shows your own pressure 🔥 and your kills ☠.
- The match has no waves and no market: the level climbs every 40 seconds, with a boss every fourth level. **The last wall standing wins.** Fire arrows (**Enter**) and the freeze (**Tab**) work as usual.
- **Esc** or ⏸ does not pause a match (your rival keeps playing): it opens a menu where you can leave, which counts as a defeat, or block your rival.
- After a match, **Rematch** starts a new one when both players press it.

**The matchmaking server.** Versus needs a server that pairs players and passes the match along; its address goes in **Settings ▸ Matchmaking server** (for example `wss://versus.example.com`). Everything goes through that server, never straight from one device to the other, so no player learns another's internet address. The server is versus-kit (a separate repository by utopick, shared with its other games).

**Your versus name.** The first time you open Versus you pick a public name made of three words, an animal, a thing and something from nature, such as `Otter_Kettle_Daisy`. The ✏️ next to it changes it later. Each name is used once per server, so if someone has yours, change a word or press **Roll again**. Other players only ever see this name: they never see your player name, your picture, or anything you type. There is no chat at all, so nobody can write to anybody. Each player on a device gets their own versus name.

**Three ways to play.**

- **Create a match** gives you a 4-letter code to share with someone you know; they type it and press **Join**. The code works once, for 10 minutes.
- **🎲 Random** pairs you with whoever is waiting and reads and types the same two languages as you.
- **👥 Friends** lists your friends, marks who is online, and lets you play them: **Play** next to a friend invites them and waits (they see a **Play** button with your name when they open Versus), and **Play any friend** waits for whichever friend is also waiting.

**Friends.** After a match by code, both players can press **➕ Add friend**. When you both press it, you become friends, and each game tells the other your player name once, so from then on you see each other's real name. That name stays on your device; the server never keeps it. **✕** in the friends list removes a friend on both sides. Random matches always show the three-word name.

**Blocking.** **🚫 Block** is in the match menu (Esc), on the screen after a match, and next to your recent rivals in **Friends**. After it, the server never pairs the two of you again, by code, at random or as friends, and a friendship ends. The other player is not told. **Unblock** in the Blocked list undoes it.

**When a rival leaves.** If your rival leaves or loses their connection mid-match, a stand-in takes over their castle and plays on at the pace they had, so you can still finish the match.

**The scoreboard.** **🏆 Scoreboard** lists wins, losses and matches played for every versus name on the server, with your own place. A match counts when both games agree on who won. A match against a stand-in counts only if you win and your rival left after the first 20 seconds; the one who left gets the loss. Two players on the same internet connection, such as siblings or classmates, count like anyone else.

**Moving to another device.** Your versus player belongs to the player profile and the browser you made it in, but you can take it to a new phone or tablet. On the old device, open Versus and press **📲 Move to another device**: it shows an 8-character code. On the new device, open Versus and press **📥 I have a transfer code** (it is also on the name screen the first time), type the code and press **Move here**. The new device then plays under the same versus name, with your friends, blocks and scores, and it also gets your friends' real names straight from the old device. The old device lets go of that versus player at once and shows that it moved; next time it opens Versus it starts a new versus name. The code works once, for 10 minutes, and only while the old device keeps showing it, so keep that screen open until the move is done. Show the code to nobody else, because whoever types it first gets your versus player. Your recent rivals stay on the old device.

## Typing each language

### Korean (한국어)

No Korean keyboard or IME needed: the game reads your physical keys as the standard **두벌식** layout and builds the syllables itself.

- One key per jamo, in writing order: 닭 = ㄷ ㅏ ㄹ ㄱ, 과 = ㄱ ㅗ ㅏ, 의 = ㅇ ㅡ ㅣ.
- **Shift** gives the double consonants and the two extra vowels: ㅃ ㅉ ㄸ ㄲ ㅆ ㅒ ㅖ.
- The bar above the keyboard shows what you have typed, composed the way a Korean keyboard would show it (typing 안ㄴ shows the next syllable starting).

### Japanese (日本語)

Type **romaji**, as with a Japanese keyboard; the kana fill in as you go. The kanji is shown next to the meaning.

- Common spellings all work: **shi / si**, **chi / ti**, **tsu / tu**, **fu / hu**, **ji / zi**, **sha / sya**, **cha / tya**, **ja / jya / zya**.
- **ん**: type **nn** before a vowel, y or n (こんにちは = ko**nn**nichiha); a single **n** is enough before other consonants and at the end of a word.
- **っ**: double the next consonant (きって = ki**tt**e, まっちゃ = ma**cch**a or ma**tch**a).
- **ー** (long vowel): the **-** key; repeating the vowel also works (コーヒー = ko-hi- or koohii).
- は as a particle is typed **ha**, を is **wo** (or o).

### Spanish (Español)

- **Accents are typed** (Settings can make them optional). Press **´** and then the vowel: á é í ó ú. **Shift + ´** then u gives **ü**.
  - On a Spanish keyboard, use your real ´ key.
  - On other keyboards, use **'** (apostrophe) then the vowel, and **"** then u for ü. On a Mac, Option+e then the vowel also works.
  - On the screen keyboard, the ´ key sits right of Ñ.
- **ñ** has its own key (Ñ on Spanish keyboards and on the screen keyboard). With optional accents, n also works.
- Punctuation such as ¿ ? ¡ ! and commas is shown but skipped: you don't type it.

### English

Letters and spaces only; capitals and punctuation are skipped.

## The castles

The meaning language picks the castle (or choose one on the title screen). Each castle has its own monsters, archers, ground, banners, music scale and drum pattern, and its own names for the market items, coins and waves.

| Castle | Monsters | Boss | Archers |
|---|---|---|---|
| **성** Korean fortress (Joseon) | dokkaebi goblins, gwisin ghosts, tigers, jeoseung saja reapers | the nine-tailed fox (구미호) | Joseon archers in gat hats |
| **Castillo** Spanish castle | trasgos, meigas on brooms, wolves, the one-eyed ojáncano | the Cuélebre, a winged serpent | Castilian archers in morion helmets |
| **Fort** English coastal fortress | pirates, ghost pirates, pirate monkeys, anchor-carrying brutes | the Pirate Captain | longbowmen with the red cross |
| **城** Japanese castle | horned barbarians, shamans, war wolves, berserkers | the barbarian warlord | ashigaru in jingasa hats |

## The market

After each wave you get a bonus and can spend your coins. Names change with the castle; what they do is the same.

| Item | Effect | Cost |
|---|---|---|
| Repair wall | +30 wall strength | 15 |
| Thicker walls | +25 maximum wall, and heals 25 (up to level 6) | 35, then +25 each level |
| Slowing defence (Haetae statues, caltrops, moat, komainu) | enemies in the lower field move 15% slower per level (up to level 3) | 50 / 90 / 140 |
| Blast (war drum, cannon, taiko) | every 25-key streak pushes all enemies back (up to level 3) | 45 / 80 / 120 |
| Fire arrows (**Enter**) | a volley destroys the closest enemy, or knocks one word off a boss (up to 5 held) | 30 |
| Freeze (talisman, holy water, smoke screen, ofuda) (**Tab**) | every enemy stops for 4 seconds (up to 5 held) | 25 |

Fire arrows and freezes skip the typing, so the words they clear don't count as learned.

## The keyboard and the hover hands

- The **screen keyboard** uses the real layout of the language you type: Korean 두벌식 (jamo printed on the keys), Spanish ISO (with Ñ and ´), Japanese JIS (with kana) or US for English. Keys sink when pressed, whether you tap them or use your real keyboard.
- **Tab** freezes (🔊 hear in practice), **Enter** fires arrows (⏭ skip in practice), **←** lets go of the target, and the small badges show how many you hold.
- **Key hints** make the next key glow gold, Shift included when needed.
- **Finger guide** shows two translucent **hover hands** resting on the home row (A S D F and J K L ;), thumbs on the space bar. The finger that should press the next key reaches for it in red, and its key is circled. For a shifted key, the little finger of the other hand reaches for Shift. The coloured strip under each key shows which finger owns it.
- **Dark keyboard** switches to the dark keycaps.

## Players, stats and ranks

**Stats** (from the title screen) shows, for the current player:

| Stat | What it counts |
|---|---|
| Best keys / min | the best keystrokes per minute in one session (sessions of 20 s and 30 keys or more) |
| Average keys / min | all correct keystrokes over all time played |
| Longest streak | the most correct keys in a row |
| Accuracy | correct keys out of all keys |
| Words typed | words completed |
| Words mastered | words typed correctly 3 or more times |
| Best score, best wave | per player, and best wave per castle |
| Time played, sessions | totals |

There is also a chart of keys per minute over the last 30 sessions (gold: defence, green: practice) and a table of the latest sessions.

**XP and ranks.** You earn 10 XP per word, 25 XP per wave cleared and a little for long streaks.

| Rank | XP |
|---|---|
| 🪵 Recruit | 0 |
| 🏹 Archer | 300 |
| 🛡️ Guard | 1,200 |
| ⚔️ Captain | 3,000 |
| 🎖️ Commander | 7,000 |
| 👑 General | 15,000 |
| 🐉 Legend | 30,000 |

**Settings ▸ Reset progress** clears the player's word progress and stats; **Delete player** removes the player from this device. Both ask you to tap twice.

## The word book and your own words

**Words** lists every topic for the current language pair, with how many words you know. Tap a topic's switch to use it in the game or leave it out; open it to see its words (tap one to hear it). Green dots count how many times you typed it right; a red dot means it has got through to the wall.

**My words** takes your own list for the current pair, one per line:

```
고양이 = cat
gato = cat [a pet]
猫(ねこ) = cat
```

- The left side is the first language of the pair in the order Korean, Japanese, Spanish, English; the screen shows which.
- Notes in [brackets] are shown, not typed.
- Japanese: kanji with the reading in brackets, `猫(ねこ)`, or kana alone.
- Entries with a space count as sentences.

## Settings

| Setting | What it does |
|---|---|
| Key hints | the next key glows |
| Screen keyboard | show or hide the keyboard (needed on phones) |
| Finger guide | the hover hands and finger colours |
| Voice | says each word you defeat, in the language you type (offline voices only; the screen lists which languages your device has) |
| Sound / Rhythm | sound effects / the drum pattern during battle |
| Dark keyboard | dark keycaps |
| Spanish accents | *Required*: á, é, ñ… must be typed. *Optional*: the plain letter works too |

## Keys at a glance

| Key | In battle | In practice |
|---|---|---|
| Letters | type | type |
| Space | space in sentences | space in sentences |
| Shift | Korean double consonants and ㅒ ㅖ, ¨ on the Spanish ´ key | same |
| ´ or ' | Spanish accent, then the vowel | same |
| Enter | fire arrows | skip the word |
| Tab | freeze | say the word |
| Backspace | let go of the target | let go |
| Esc | let go, or pause (in versus: the leave menu) | pause |

## Troubleshooting

- **The ´ key does nothing on my keyboard.** Press ´ and then the vowel (not both at once). On keyboards without ´, use the apostrophe '.
- **No voice.** The game only uses voices installed on your device, so it never needs the network. Add a voice for the language in your system's speech settings (Settings shows which ones it found).
- **My players are gone.** Players are saved in the browser you play in. Another browser, a private window, or the installed app versus the website can each have their own players.
- **Full screen doesn't appear.** It shows only where the browser allows it (not on iPhone).
- **It looks old after an update.** Reload the page; the offline copy refreshes when you are online.
