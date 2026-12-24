# M.P.I.Q.

A quiz: buzz in and answer; three points win.

| Fact | Value |
|---|---|
| Type | [4-player](README.md#4-player) |
| Controls | A to buzz, then A, B or Z to answer. |
| Overlay (USA) | 33, `mg_mpiq` |
| ROM (USA) | `0x204F90`, 28,688 bytes, 61 functions |
| Files (MainFS) | directory 66 |

## Details

Buzzing early hides the rest of the question. Questions do not repeat within a game, and some are only asked when the save file holds certain records. The code also has an endless mode that is switched off; it was run successfully in an emulator.

## In the code

Functions: [`mg_mpiq`](../../config/us/names/mg_mpiq.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
