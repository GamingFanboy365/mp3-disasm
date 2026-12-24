# Boulder Ball

One player at the top of a slope rolls boulders at three climbers.

| Fact | Value |
|---|---|
| Type | [1 vs. 3](README.md#1-vs-3) |
| Controls | Top: stick to aim, A to drop. Climbers: stick to move. |
| Overlay (USA) | 4, `mg_boulder_ball` |
| ROM (USA) | `0x12DD30`, 16,096 bytes, 25 functions |
| Files (MainFS) | directory 37 |

## Details

A boulder keeps gaining speed on the way down until it reaches a fixed maximum. It can bounce off the walls.

## In the code

Functions: [`mg_boulder_ball`](../../config/us/names/mg_boulder_ball.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
