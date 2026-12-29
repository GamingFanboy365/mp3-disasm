# Mario Puzzle Party Advance

A new Game Boy Advance version of Mario's Puzzle Party Pro, the puzzle from the N64
game's mini-game room. The program is
written from scratch in C after the rules in the N64 code. Graphics and sound come
out of your own Mario Party 3 ROM when you build it, so nothing of Nintendo's is in
this folder, except for the boot logo that every GBA cartridge must contain.

- **Title screen** with the five best scores of each mode and who set them.
- **Endless** goes on until the board is full; every score counts.
- **Speed Up** is Endless with pieces that fall faster on every level, up to three times as
  fast from level 9 on. The N64 game has nothing like it.
- **3 Minutes** is the mode of the N64 game. As there, a round counts only if you last
  until the time is up.
- Records, the last character and the last mode are saved on the cartridge.

## Building

You need `arm-none-eabi-gcc` with newlib, `make`, Python 3.9 or later with `numpy` and
`pillow`, and a ROM of Mario Party 3: USA, Europe, Japan or the prototype.

```sh
make ROM=/path/to/mario-party-3.z64
```

The game is `build/puzzle-party-advance.gba` (4 MB). It holds Nintendo's graphics and music, so it
is for your own use: do not share or commit it. The USA, Europe and prototype ROMs give
the same file; with the Japanese one the lettering differs a little.

## Controls

| Key | Title | Game |
|---|---|---|
| Left, Right | mode | move |
| Up | character | drop at once; line in the pause menu |
| Down | character | fall faster; line in the pause menu |
| A, B | A starts | swap the two colours; in the pause menu A chooses, B goes on |
| R | | drop at once |
| Start | start | pause; again to go on |

The pause menu has **Continue**, **Title screen** and **Return to menu**. The last one goes
back to the menu of an EZ-Flash IV or Omega; elsewhere it starts the game anew. Either way
out of Endless or Speed Up keeps its score.

For other cartridges and for emulators, `make MENU=no ROM=...` makes a build without that
line: `build-no-menu/puzzle-party-advance.gba`. Both builds use the same save file.

**White screen on a real GBA?** Hold Select while you switch it on. That forces the slow
cartridge timing; see [HARDWARE.md](HARDWARE.md#3-cartridge-speed).

## Rules

They are those of the N64 code (overlay 31, `mg_marios_puzzle_party`):

- Pairs of two different colours fall into 4 columns, 10 blocks high.
- Two or more touching blocks of a colour vanish. Each is worth 1 point, and 1 more for
  every step of a chain.
- After every 10 removed blocks a Thwomp comes. It covers two columns and crushes the
  higher one down to the other, which leaves flat blocks.
- At 100, 200, 300… points garbage falls: 4, 5, 6, 7 and then always 8 blocks. It
  vanishes when something beside it does, for no points.
- The game is lost when the next pair has no room. It never gets faster, only fuller,
  except in Speed Up: there the fall gains 15 pixels a second per level, which is every
  100 points, from 60 up to 180.

## Saves

The records are in ordinary 32 KB SRAM, so the save file is a plain `.sav` that emulators
and flash carts can exchange. It must have the same name as the game. Saves from before
Speed Up existed are read and keep their two lists.

## Files

| File | |
|---|---|
| `rules.c` | the game itself, without any hardware access |
| `main.c` | screens, drawing, keys |
| `sound.c` | music and effects by DMA |
| `save.c` | records in SRAM |
| `cartbus.c`, `crt0.S`, `gba.ld` | cartridge speed, return to the menu, start-up, memory layout |
| `convert.py`, `sound_from_rom.py` | make graphics and sound from the ROM |
| `make_cartridge.py` | writes and checks the cartridge header |
| `test/` | tests |

The lettering is the N64 game's own: the headings are set from the letters and with the
spacing of the explanation screen, the rest is the font of the messages with its own
letter widths, drawn dot by dot.

The background is scaled from 320 to 240 pixels and uses 128 colours, chosen so that the
rainbow keeps its own.

Songs and effects are played on the computer while building, with the note data and
samples of the ROM, and stored as finished 8-bit recordings at 18157 Hz. The music
therefore takes most of the space, and hardly any time while playing.

## Tests

```sh
make test ROM=/path/to/mario-party-3.z64
```

This needs `gcc` and the mGBA library (`libmgba-dev`) as well. It plays 3000 random
games against the rules on the computer, then tests the finished cartridge in mGBA:
records, both modes, damaged saves, a start with garbage in every register, sound,
stack depth, speed and the return to the menu.
