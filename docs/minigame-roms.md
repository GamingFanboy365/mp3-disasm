# Mini-game ROMs

`tools/make_minigame_rom.py` cuts one mini-game out of your own ROM and makes a ROM
that holds only that mini-game:

```sh
tools/make_minigame_rom.py rom.z64 --list
tools/make_minigame_rom.py rom.z64 coconut-conk
tools/make_minigame_rom.py rom.z64 all
```

It writes to `build/<version>/minigames/` unless `-o` says otherwise. The result
contains the game's code and assets, so like everything in `build/` it is for your
own use and must not be shared or committed.

| Option | Effect |
|---|---|
| `--characters peach,dk,yoshi,wario` | characters of players 1 to 4 |
| `--difficulty 0` to `3` | skill of the computer players |
| `--skip-explanation` | start with the mini-game instead of its explanation |
| `--endless` | Puzzle Party Pro only: no time limit, play until the board is full |
| `--all-files` | keep the whole main archive (see [What is left out](#what-is-left-out)) |

## What you get

- The ROM starts at the explanation screen, as in the mini-game room. There you can
  practise, read the rules and start.
- After the mini-game it returns to the explanation screen and starts afresh.
- Players without a controller are played by the computer.
- In 1-vs-3 and 2-vs-2 mini-games player 1 is in the first team, but the game itself
  shuffles the places within a team.
- The four Game Guy games and Stardust Battle have no explanation screen in the game,
  so their ROMs start with the mini-game. Game Guy's stake is always 10 coins.
- Records are kept if the emulator or cartridge offers a 16 Kbit EEPROM. An emulator
  that does not know the new ROM may guess another save type; set it by hand then. The
  mini-game plays without it too, it only forgets the records.

## Puzzle Party Pro

The original keeps one best score. The ROM of this mini-game (72) shows and saves the
best five beside the board; places 2 to 5 use the save space of other mini-games'
records, which this ROM does not need. With `--endless` the clock stands still, and the
score counts when the board is full.

There is also a [version for Game Boy Advance](../gba/puzzle-party-advance/README.md), written
anew.

## How it works

**One hook.** Every scene change goes through `scene_goto`. Its first two instructions
become a jump to a short routine that lets the change into the mini-game pass and turns
every other one into a fresh start. So it needs no patch at the boot screens, at the
quit option or in the mini-games. A fresh start:

1. creates save data with default records if there is none, and otherwise saves it,
   as the mini-game room does;
2. sets up players, teams, characters and skill in `player_data`;
3. writes the number to `minigame_current`, and sets save flags `0x0D` (free play, which
   skips the board's results) and `0x1C` (called from the mini-game room);
4. makes the start scene the bottom entry of `scene_history`. Battle mini-games get two
   entries: without a scene before it, their explanation starts a process at address 0
   for its host and crashes.

The routine replaces the scrambled 64DD code at `0x80071C8C`, which nothing calls (see
[unused content](unused.md#scrambled-64dd-code)).

**A new layout.** The main segment stays where it is. Behind it come only the overlays
and assets that are needed. Positions in the overlay table are updated, and so are the
places in the main segment that load the ROM address of an asset region.

**The save chip.** All three releases hang on purpose if the 16 Kbit EEPROM is missing
or smaller: `eeprom_init_handler` ends in one of two empty loops. The tool turns both into
the error return that the rest of the game already handles. The prototype has that return
instead of the loops.

**The checksum.** The boot code checks two words in the header against the first
megabyte after itself, so they are computed again. `tools/mp3/checksum.py` gives the
original words for all four supported ROMs.

## What is left out

- all other overlays: boards, menus, story, results, the other mini-games
- the HVQ pictures, which only boards, results and menus show
- the directories of the main archive (MainFS) that the mini-game does not use; their
  files stay in the list with 4 empty bytes, so that ids do not change

Messages, music and sound effects are kept whole, because their banks are shared.

## How big each one is

For the USA version: machine instructions of the mini-game's own code, how many of them
are floating-point, and how many 3D models it loaded in a test run, characters included.
Models of the explanation screen are not counted. Where a run ended before the mini-game
did, models that come later may be missing.

This also tells how hard a new version for a weaker console would be. The code cannot be
compiled for one: it is N64 machine code and calls the N64's 3D engine all the time. A
mini-game has to be written anew, as was done for
[Mario Puzzle Party Advance](../gba/puzzle-party-advance/README.md). The two puzzle games (31 and
72) suit that best: they are the only ones without 3D models of their own.

| No. | Mini-game | Kind | Instructions | Floating-point | Models |
|---:|---|---|---:|---:|---:|
| 1 | Hand, Line and Sinker | 1 vs 3 | 6,488 | 26% | 15 |
| 2 | Coconut Conk | 1 vs 3 | 5,488 | 14% | 22 |
| 3 | Spotlight Swim | 1 vs 3 | 7,368 | 15% | 16 |
| 4 | Boulder Ball | 1 vs 3 | 3,928 | 20% | 15 |
| 5 | Crazy Cogs | 1 vs 3 | 6,044 | 14% | 21 |
| 6 | Hide and Sneak | 1 vs 3 | 6,772 | 14% | 14 |
| 7 | Ridiculous Relay | 1 vs 3 | 11,460 | 21% | 19 |
| 8 | Thwomp Pull | 1 vs 3 | 9,456 | 18% | 37 |
| 9 | River Raiders | 1 vs 3 | 7,812 | 19% | 18 |
| 10 | Tidal Toss | 1 vs 3 | 5,172 | 22% | 10 |
| 11 | Eatsa Pizza | 2 vs 2 | 3,544 | 22% | 11 |
| 12 | Baby Bowser Broadside | 2 vs 2 | 10,480 | 16% | 20 |
| 13 | Pump, Pump and Away | 2 vs 2 | 11,572 | 17% | 25 |
| 14 | Hyper Hydrants | 2 vs 2 | 6,416 | 20% | 16 |
| 15 | Picking Panic | 2 vs 2 | 8,964 | 18% | 19 |
| 16 | Cosmic Coaster | 2 vs 2 | 6,244 | 20% | 26 |
| 17 | Puddle Paddle | 2 vs 2 | 11,808 | 18% | 21 |
| 18 | Etch 'n' Catch | 2 vs 2 | 6,976 | 18% | 14 |
| 19 | Log Jam | 2 vs 2 | 8,508 | 17% | 19 |
| 20 | Slot Synch | 2 vs 2 | 8,084 | 17% | 13 |
| 21 | Treadmill Grill | 4 players | 5,496 | 23% | 22 |
| 22 | Toadstool Titan | 4 players | 9,472 | 21% | 22 |
| 23 | Aces High | 4 players | 8,296 | 29% | 19 |
| 24 | Bounce 'n' Trounce | 4 players | 5,252 | 25% | 18 |
| 25 | Ice Rink Risk | 4 players | 2,796 | 24% | 13 |
| 26 | Locked Out | duel | 4,572 | 24% | 25 |
| 27 | Chip Shot Challenge | 4 players | 5,024 | 25% | 31 |
| 28 | Parasol Plummet | 4 players | 5,056 | 18% | 10 |
| 29 | Messy Memory | 4 players | 11,656 | 18% | 9 |
| 30 | Picture Imperfect | 4 players | 4,496 | 3% | 8 |
| 31 | Mario's Puzzle Party | 4 players | 10,680 | 11% | 1 |
| 32 | The Beat Goes On | 4 players | 6,712 | 13% | 16 |
| 33 | M.P.I.Q. | 4 players | 6,968 | 6% | 18 |
| 34 | Curtain Call | 4 players | 5,576 | 6% | 16 |
| 35 | Water Whirled | 4 players | 4,592 | 28% | 13 |
| 36 | Frigid Bridges | 4 players | 7,520 | 21% | 25 |
| 37 | Awful Tower | 4 players | 7,280 | 16% | 15 |
| 38 | Cheep Cheep Chase | 4 players | 8,604 | 16% | 20 |
| 39 | Pipe Cleaners | 4 players | 4,424 | 6% | 11 |
| 40 | Snowball Summit | 4 players | 9,964 | 21% | 15 |
| 41 | All Fired Up | duel | 4,068 | 26% | 10 |
| 42 | Stacked Deck | duel | 9,788 | 20% | 14 |
| 43 | Three Door Monty | duel | 7,388 | 11% | 18 |
| 44 | Rockin' Raceway | 4 players | 11,600 | 20% | 13 |
| 45 | Merry-Go-Chomp | duel | 6,632 | 22% | 16 |
| 46 | Slap Down | duel | 4,928 | 10% | 11 |
| 47 | Storm Chasers | duel | 7,108 | 16% | 16 |
| 48 | Eye Sore | duel | 5,276 | 20% | 14 |
| 49 | Vine With Me | battle | 12,396 | 22% | 13 |
| 50 | Popgun Pick-Off | battle | 6,908 | 14% | 6 |
| 51 | End of the Line | battle | 6,912 | 18% | 24 |
| 52 | Bowser Toss | battle | 9,708 | 24% | 15 |
| 53 | Baby Bowser Bonkers | battle | 5,784 | 25% | 13 |
| 54 | Motor Rooter | battle | 12,012 | 11% | 11 |
| 55 | Silly Screws | battle | 6,432 | 15% | 19 |
| 56 | Crowd Cover | battle | 6,984 | 16% | 8 |
| 57 | Tick Tock Hop | battle | 8,896 | 13% | 11 |
| 58 | Fowl Play | battle | 9,088 | 26% | 6 |
| 59 | Winner's Wheel | item | 4,656 | 16% | 11 |
| 60 | Hey, Batter, Batter! | item | 4,208 | 12% | 15 |
| 61 | Bobbing Bow-loons | item | 3,936 | 16% | 20 |
| 62 | Dorrie Dip | item | 4,520 | 15% | 21 |
| 63 | Swinging with Sharks | item | 5,328 | 24% | 19 |
| 64 | Swing 'n' Swipe | item | 6,372 | 18% | 11 |
| 66 | Stardust Battle | Story Mode | 14,532 | 23% | 18 |
| 67 | Game Guy's Roulette | Game Guy | 4,904 | 12% | 12 |
| 68 | Game Guy's Lucky 7 | Game Guy | 7,660 | 11% | 14 |
| 69 | Game Guy's Magic Boxes | Game Guy | 6,672 | 9% | 8 |
| 70 | Game Guy's Sweet Surprise | Game Guy | 7,284 | 11% | 9 |
| 71 | Dizzy Dinghies | other | 3,944 | 29% | 13 |
| 72 | Mario's Puzzle Party Pro | other | 10,680 | 11% | 1 |

## Tested

Every ROM of the USA version was run in Mupen64Plus from the explanation through the start
of the mini-game with random input, most of them until the mini-game had ended and the ROM
had started over. Those of Europe, Japan and the prototype ran for 4,000 frames each, which is
past the start of the mini-game but not always to its end. A trace of all file loads checked that no mini-game asks for a file that
was left out.
They were not played properly, not tried on a real N64, and only in one emulator.
