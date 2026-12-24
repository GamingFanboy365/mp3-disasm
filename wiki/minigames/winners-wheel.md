# Winner's Wheel

Stop a lit wheel to win the item it lands on.

| Fact | Value |
|---|---|
| Type | [Item](README.md#item) |
| Controls | A to stop. |
| Overlay (USA) | 59, `mg_winners_wheel` |
| ROM (USA) | `0x2CF3B0`, 19,136 bytes, 56 functions |
| Files (MainFS) | directory 92 |

## Details

There are six prizes and ten seconds to press. The light runs four to seven steps further at random before it stops.

## In the code

Functions: [`mg_winners_wheel`](../../config/us/names/mg_winners_wheel.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
