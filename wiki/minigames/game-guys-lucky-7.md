# Game Guy's Lucky 7

Climb a stair by hitting a dice block once or twice and end higher than Game Guy.

| Fact | Value |
|---|---|
| Type | [Game Guy](README.md#game-guy) |
| Controls | A to hit the block, then answer whether to roll again. |
| Overlay (USA) | 67, `mg_game_guys_lucky_7` |
| ROM (USA) | `0x3010E0`, 31,792 bytes, 67 functions |
| Files (MainFS) | directory 100 |

## Details

Winning or drawing doubles the coins. The seventh step pays ten times the stake; going past it loses everything.

## In the code

Functions: [`mg_game_guys_lucky_7`](../../config/us/names/mg_game_guys_lucky_7.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
