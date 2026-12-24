# Eatsa Pizza

Two teams eat their way through a giant pizza; the team that eats more wins.

| Fact | Value |
|---|---|
| Type | [2 vs. 2](README.md#2-vs-2) |
| Controls | Stick to move, A repeatedly to eat. |
| Overlay (USA) | 11, `mg_eatsa_pizza` |
| ROM (USA) | `0x161750`, 14,528 bytes, 26 functions |
| Files (MainFS) | directory 44 |

## Details

Toppings need more presses than the base. The game counts eaten picture pixels, and computer players look for the part of the pizza with the most left.

## In the code

Functions: [`mg_eatsa_pizza`](../../config/us/names/mg_eatsa_pizza.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
