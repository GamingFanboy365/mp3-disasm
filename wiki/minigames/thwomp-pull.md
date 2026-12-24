# Thwomp Pull

Thwomps call out buttons; pressing the right one at the right time pulls the sled forward.

| Fact | Value |
|---|---|
| Type | [1 vs. 3](README.md#1-vs-3) |
| Controls | Solo: A, B and Z. Team: one player each for Z, B and A. |
| Overlay (USA) | 8, `mg_thwomp_pull` |
| ROM (USA) | `0x14A810`, 39,632 bytes, 12 functions |
| Files (MainFS) | directory 41 |

## Details

A wrong button confuses the Thwomps and costs time. One function updates both teams, so solo and team follow the same rules.

## In the code

Functions: [`mg_thwomp_pull`](../../config/us/names/mg_thwomp_pull.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
