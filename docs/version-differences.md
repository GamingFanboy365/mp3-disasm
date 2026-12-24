# Version differences

Addresses are RAM addresses. Everything here was read from the ROMs and their
disassembly; nothing on this page was tested on hardware or in an emulator.

## Data

Compared with the 4,767 MainFS files of the USA release, by content:

| Version | MainFS files | Contents not in USA | USA contents missing |
|---|---|---|---|
| Europe | 4,777 | 395 | 386 |
| Japan | 4,761 | 582 | 589 |
| Prototype | 4,767 | 0 | 0 |

The 35 backgrounds and 78 mini-game pictures decode to the same images
everywhere. Japan has one sound effect fewer (548 instead of 549). Message
banks are compared in [formats/text.md](formats/text.md).

## USA prototype

All assets and messages are those of the USA release. Only code differs:

- **Boot shortcuts.** Main code at `0x8000F01C` checks the controller before
  picking the first scene.

  | Held at boot | Scene |
  |---|---|
  | A + B + Z | full debug menu (127) |
  | A | tidied debug menu (0) |
  | Z | story record viewer (102) |
  | B | save setup (89), if the byte at `0x800CEF18` is `0x91` |

- **Crash screen.** A thread started from `0x80035FAC` prints registers and
  engine state after a fault (code at `0x8000E390`). The releases have neither
  the code nor its strings.
- **Save defaults.** Function `0x800507C0` (USA `0x8004FCF0`) can set ten unlock
  flags where the USA release sets none.
- Of the overlays, only 103 differs: it repeats the A button check.

## Europe

- An extra overlay, 106, is a language screen, so later overlays are numbered
  one higher than in the other versions.
- The full debug menu has four more entries: `STAFF`, `MLANGSEL`, `MGROOM` and
  `MESS`.
- Four mini-game timers were changed:

  | Mini-game | Start value, others | Start value, Europe | Shown, others | Shown, Europe |
  |---|---|---|---|---|
  | Baby Bowser Broadside | 900 | 720 | 30 | about 20 |
  | Puddle Paddle | 900 | 720 | 30 | about 20 |
  | Motor Rooter | 1800 | 1440 | 60 | about 38 |
  | Eye Sore | 1800 | 1250 | 60 | 50 |

  Start values are in game updates. If the PAL game runs 25 updates a second,
  which is an assumption, the first three last almost as long as before and only
  the number on screen is lower.

## Japan

- The full debug menu has one more entry, `LAST5TURN` (scene 81), and the tidied
  menu leaves the message viewer blank.
- `rumble_shutdown` turns the motors off; the other versions re-initialise them.
- It has no development-kit detection constants in its OS library code.
- After the MainFS comes a small extra table of nine files, at ROM `0x11E4638`.
