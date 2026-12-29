# Version differences

Addresses are RAM addresses. Everything here was read from the ROMs and their
disassembly. A few points were also run: see [emulator-tests.md](emulator-tests.md).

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

- **Crash screen.** A thread started by `fault_thread_start`
  prints registers and engine state after a fault (`fault_draw_report`,
  `0x8000E390`). It draws straight into all three framebuffers. The releases have neither
  the code nor its strings.
- **Save defaults.** Function `0x800507C0` (USA `0x8004FCF0`) can set ten unlock
  flags where the USA release sets none.
- **Save chip.** Without a 16 Kbit EEPROM the prototype starts and does not save. The
  releases check the size too and hang on purpose, in an empty loop at `0x8000C2A8` (no
  chip) or `0x8000C2C0` (a smaller one).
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

  Start values are in game updates. At 25 updates a second (see below), the
  first three last almost as long as before and only the number on screen is
  lower.
- **Retimed for 50 Hz.** 825 functions have different code from the USA release,
  many of them only to keep the original pace. Waits and durations are multiplied
  by 5/6, and speeds by 6/5, which is what going from 30 to 25 updates a second
  calls for. In changed functions of equal length, 380 of the 548 changed
  integer constants are 5/6 of the USA value. A few functions do the sum when
  called instead, such as `duel_gate_guy_view_shake_start` and
  `party_view_zoom_ease_process`.
- `audio_handle_frame` first asks `osAiGetStatus` whether the audio hardware is
  full, and if so skips the frame. The USA release has no such check, nor that
  library function.
- The language screen (`language_select`) shows four options. Left and right
  move one to the centre and enlarge it.

## Japan

- The full debug menu has one more entry, `LAST5TURN` (scene 81), and the tidied
  menu leaves the message viewer blank.
- The message viewer (`debug_message_check`) first loads six characters with
  their faces, fades out and in several times and shows one message. L hides and
  shows its window. The other versions go straight to the viewer.
- Of its 11,654 functions, 504 have different code from the USA release.
- `osSyncVPrintf`, `rmonPrintf` and `__osInitialize_autodetect` are empty.
- `rumble_shutdown` turns the motors off; the other versions re-initialise them.
- It has no development-kit detection constants in its OS library code.
- After the MainFS comes a small extra table of nine files, at ROM `0x11E4638`.
