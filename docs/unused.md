# Unused content

What the ROMs contain but the game does not appear to use. Some of these leads
had been documented by the community before; each one listed here was checked
again against the ROMs.

"Nothing refers to it" is the result of a static search: no call, pointer or
literal was found. A reference computed at run time could be missed, and
nothing here was tested in an emulator. Sprites and models have their own
page: [unused-assets.md](unused-assets.md).

## Code

| What | USA | Europe | Japan | Prototype |
|---|---|---|---|---|
| Developer pause menu | `0x80048EE8` | `0x80048F28` | `0x80048DD0` | `0x800499B8` |
| Memory box (test for its flag) | `0x8004853C` | `0x8004857C` | `0x8004842C` | `0x80048FFC` |
| TV safe frame (test for its flag) | `0x8004E30C` | `0x8004E34C` | `0x8004E1AC` | `0x8004EDDC` |

- **Developer pause menu.** Items `CANCEL RESET LIGHT INFO MUSSTP SE STP`.
  Nothing refers to it in any version; the game uses a different pause menu.
- **Memory box.** Shows the counts `OVL`, `OBJ` and `PRC` and heap use. Only the
  unused pause menu can turn it on.
- **TV safe frame.** Four one-pixel lines, x 24 to 296 and y 16 to 224. Also
  only enabled by the unused pause menu.
- **Character locks.** The setup screen refuses characters 3 and 7 unless save
  flags `0x2E` and `0x2F` are set, but creating a save always sets both.

### Unreferenced functions in the main segment

In the USA version 205 functions below `0x80071B00` have no call, no pointer and
no address built in code, in the main segment or any overlay. Many are library
leftovers. The notable ones, also described in
[main-segment.md](main-segment.md):

| Address | What it does |
|---|---|
| `0x80009F64`-`0x8000A228` | stream reader for MainFS files: open, close, read, seek |
| `0x8000C538` | writes any range of the EEPROM |
| `0x80035974` | resizes a block in the temporary heap |
| `0x80047F50` | creates a child object process |
| `0x8004DCFC`, `0x8004DFE4` | remove and replace debug text |
| `0x8004F23C`, `0x8004F26C` | allocate and free on a process heap |
| `0x800528EC` | removes sprite group members |
| `0x80055DBC` | another sprite data loader |
| `0x80052A90`, `0x80062A30` | not identified |

### Scrambled 64DD code

`0x80071C8C`-`0x80072020` is stored scrambled in the ROM: two bytes of each
instruction are offset by a key taken from the block's own address. The routine
that would restore it, `0x80071B50`, is never called. Its address appears once,
in a table of 113 function pointers at `0x80096120` that nothing refers to. The
restored code sets the reset type to 2 and writes a country code to the start of
RAM, which fits handing control to a 64DD disk. The split shows it restored,
and the build scrambles it again.

## Scenes

The overlay numbers are those of the USA version; add one from 106 on for
Europe. See [overlays.md](overlays.md) for the evidence.

| Overlay | What it is | How it can be reached |
|---|---|---|
| 0, 127 | the two debug menus | not in the releases; boot shortcut in the prototype |
| 86, 87 | animation viewers | 86 from the debug menus; nothing refers to 87 |
| 89 | save setup, sets unlock flags | no caller found in the USA release; boot shortcut in the prototype |
| 102 | player record viewer | no caller found in the USA release; boot shortcut in the prototype |
| 118 | message viewer | debug menus |
| 126 | empty slot, labelled `SAMPLE` in the full debug menu | debug menu |

The tidied menu has 80 entries and the full one 100.

## Text

- **Script of Mario Party 2.** Every language bank with 107 files holds the
  previous game's messages: `de`, `fr`, `it` and `es` in the USA, Japanese and
  prototype ROMs, and also `en` in the Japanese ROM. No ROM contains an Italian
  translation of Mario Party 3.
- **Unselectable banks.** The USA ROM also carries the complete Japanese script,
  but start-up code always selects English and no other direct write to the
  language was found. The Japanese ROM likewise always selects Japanese.
- 50 strings in the USA English bank and 37 in the Japanese bank are blank.

## Sound

- 47 of the 131 song slots hold the same two-note placeholder, and it is the
  only song that uses instrument bank 0. The slots are listed in
  [formats/audio.md](formats/audio.md).
- Songs 105 and 106 are identical, as are effect pairs 68/106, 118/122, 252/256
  and 268/270.

Whether each of the other songs and effects is played has not been traced.

## Pictures

- MainFS file 23/208 is a red "Now Printing" card that stands in for a mini-game
  screenshot. Entry 64 of the mini-game table refers to it; whether that entry
  can appear has not been traced.
- All 35 backgrounds are referenced.
