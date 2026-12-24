# Etch 'n' Catch

Toad has been turned into a stamp; partners draw a line round him together to free him.

| Fact | Value |
|---|---|
| Type | [2 vs. 2](README.md#2-vs-2) |
| Controls | Stick to move the crayon. |
| Overlay (USA) | 18, `mg_etch_n_catch` |
| ROM (USA) | `0x19CEF0`, 28,304 bytes, 39 functions |
| Files (MainFS) | directory 51 |

## Details

The code stores the drawn trail as points and tests whether they close a loop round Toad.

## In the code

Functions: [`mg_etch_n_catch`](../../config/us/names/mg_etch_n_catch.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
