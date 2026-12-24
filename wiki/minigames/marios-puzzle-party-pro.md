# Mario's Puzzle Party Pro

A solo version of Mario's Puzzle Party: score as much as you can in three minutes.

| Fact | Value |
|---|---|
| Type | [Special](README.md#special) |
| Controls | Stick to move, A or B to rotate, Z to drop. |
| Overlay (USA) | 31, `mg_marios_puzzle_party` |
| ROM (USA) | `0x1F3B90`, 43,328 bytes, 59 functions |
| Files (MainFS) | directory 64 |

## Details

Garbage falls after every 100 points. Losing before the three minutes are up means the score is not saved. It has its own entry in the mini-game table but runs the same code as the four-player game.

## In the code

Functions: [`mg_marios_puzzle_party`](../../config/us/names/mg_marios_puzzle_party.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
