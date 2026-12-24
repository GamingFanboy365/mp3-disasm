# Hide and Sneak

Three players pick hiding places on a stage while the curtain is open; the seeker then guesses one of them.

| Fact | Value |
|---|---|
| Type | [1 vs. 3](README.md#1-vs-3) |
| Controls | Seeker: stick to move, A to press a switch. Others: stick to choose a hiding place. |
| Overlay (USA) | 6, `mg_hide_and_sneak` |
| ROM (USA) | `0x137C00`, 28,096 bytes, 74 functions |
| Files (MainFS) | directory 39 |

## Details

Every guess removes that hiding place, so the choice gets smaller. Computer players never choose the place they used last.

## In the code

Functions: [`mg_hide_and_sneak`](../../config/us/names/mg_hide_and_sneak.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
