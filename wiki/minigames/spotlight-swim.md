# Spotlight Swim

Three players each steer a searchlight and try to get all three beams on the swimmer at once.

| Fact | Value |
|---|---|
| Type | [1 vs. 3](README.md#1-vs-3) |
| Controls | Swimmer: stick to swim, A to dive. Others: stick to move the beam. |
| Overlay (USA) | 3, `mg_spotlight_swim` |
| ROM (USA) | `0x1263E0`, 31,056 bytes, 71 functions |
| Files (MainFS) | directory 36 |

## Details

The swimmer pauses for a moment after a dive, which is the best chance to catch them.

## In the code

Functions: [`mg_spotlight_swim`](../../config/us/names/mg_spotlight_swim.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
