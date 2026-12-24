# Cosmic Coaster

Two-seat coasters race to the goal while avoiding signs.

| Fact | Value |
|---|---|
| Type | [2 vs. 2](README.md#2-vs-2) |
| Controls | Stick left/right to lean. |
| Overlay (USA) | 16, `mg_cosmic_coaster` |
| ROM (USA) | `0x18ABD0`, 26,224 bytes, 39 functions |
| Files (MainFS) | directory 49 |

## Details

Hitting a sign slows the coaster. The track is made of a few rail pieces that are reused as the car moves on. The best time is kept as a record.

## In the code

Functions: [`mg_cosmic_coaster`](../../config/us/names/mg_cosmic_coaster.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
