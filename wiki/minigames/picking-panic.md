# Picking Panic

One partner takes cherries from Woody and throws them so that the other can drop them in a basket.

| Fact | Value |
|---|---|
| Type | [2 vs. 2](README.md#2-vs-2) |
| Controls | Hold A to grab, let go to release. |
| Overlay (USA) | 15, `mg_picking_panic` |
| ROM (USA) | `0x181950`, 37,504 bytes, 16 functions |
| Files (MainFS) | directory 48 |

## Details

How far the cherries fly depends on their size, so the timing changes with every throw.

## In the code

Functions: [`mg_picking_panic`](../../config/us/names/mg_picking_panic.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
