# Hyper Hydrants

One partner pumps while the other aims a hose at flames made by a Podoboo.

| Fact | Value |
|---|---|
| Type | [2 vs. 2](README.md#2-vs-2) |
| Controls | Hose: stick to aim, A to spray. Pump: A to push down, B or Z to pull up. |
| Overlay (USA) | 14, `mg_hyper_hydrants` |
| ROM (USA) | `0x17B3B0`, 26,016 bytes, 32 functions |
| Files (MainFS) | directory 47 |

## Details

The reach of the water falls as you spray. The code follows single drops of water and tests them against the fires.

## In the code

Functions: [`mg_hyper_hydrants`](../../config/us/names/mg_hyper_hydrants.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
