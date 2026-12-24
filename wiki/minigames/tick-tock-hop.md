# Tick Tock Hop

Stand on a clock and jump over the minute hand.

| Fact | Value |
|---|---|
| Type | [Duel](README.md#duel) |
| Controls | A to jump. |
| Overlay (USA) | 57, `mg_tick_tock_hop` |
| ROM (USA) | `0x2BCE10`, 36,160 bytes, 86 functions |
| Files (MainFS) | directory 90 |

## Details

Every pass makes the hand a little faster, and it turns back at random. The count ends at 99.

## In the code

Functions: [`mg_tick_tock_hop`](../../config/us/names/mg_tick_tock_hop.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
