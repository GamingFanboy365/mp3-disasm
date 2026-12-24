# Mario's Puzzle Party

A falling-block puzzle: join two or more blocks of the same colour to clear them.

| Fact | Value |
|---|---|
| Type | [4-player](README.md#4-player) |
| Controls | Stick to move, A or B to rotate, Z to drop. |
| Overlay (USA) | 31, `mg_marios_puzzle_party` |
| ROM (USA) | `0x1F3B90`, 43,328 bytes, 59 functions |
| Files (MainFS) | directory 64 |

## Details

A Thwomp comes down after ten blocks have been cleared and squashes what is below. Garbage blocks break when a neighbour is cleared.

## In the code

Functions: [`mg_marios_puzzle_party`](../../config/us/names/mg_marios_puzzle_party.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
