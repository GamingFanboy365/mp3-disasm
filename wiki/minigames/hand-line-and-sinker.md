# Hand, Line and Sinker

A lone angler fishes for three rivals who have been turned into fish. The angler wins only by catching all three before time runs out.

| Fact | Value |
|---|---|
| Type | [1 vs. 3](README.md#1-vs-3) |
| Controls | Angler: stick left/right to aim, stick down to set the distance, A to cast. Fish: stick to steer, A to swim forward. |
| Overlay (USA) | 1, `mg_hand_line_and_sinker` |
| ROM (USA) | `0x11A480`, 26,432 bytes, 41 functions |
| Files (MainFS) | directory 34 |

## Details

The hand can still be nudged a little after the cast. Computer anglers get a random aiming error that depends on their level.

## In the code

Functions: [`mg_hand_line_and_sinker`](../../config/us/names/mg_hand_line_and_sinker.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
