# Coconut Conk

One player hides in a barrel while three others stand on palm trees and shake coconuts down on it.

| Fact | Value |
|---|---|
| Type | [1 vs. 3](README.md#1-vs-3) |
| Controls | Barrel: stick to roll. Trees: stick to move, A then Z to Ground Pound. |
| Overlay (USA) | 2, `mg_coconut_conk` |
| ROM (USA) | `0x120BC0`, 22,560 bytes, 55 functions |
| Files (MainFS) | directory 35 |

## Details

The barrel has momentum: the code speeds it up and brakes it gradually, and it bounces off the edges of the beach.

## In the code

Functions: [`mg_coconut_conk`](../../config/us/names/mg_coconut_conk.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
