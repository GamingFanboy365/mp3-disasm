# Unused content

What the ROMs contain but the game does not appear to use. Some of these leads
had been documented by the community before; each one listed here was checked
again against the ROMs.

"Nothing refers to it" is the result of a static search: no call, pointer or
literal was found. A reference computed at run time could be missed, and
nothing here was tested in an emulator. Sprites and models are still being
checked.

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
