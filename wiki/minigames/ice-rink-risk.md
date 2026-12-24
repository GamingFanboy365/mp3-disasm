# Ice Rink Risk

Dodge spiked shells that slide around an ice rink.

| Fact | Value |
|---|---|
| Type | [4-player](README.md#4-player) |
| Controls | Stick to move, A to jump. |
| Overlay (USA) | 25, `mg_ice_rink_risk` |
| ROM (USA) | `0x1D1C40`, 11,568 bytes, 26 functions |
| Files (MainFS) | directory 58 |

## Details

A shell gets faster the longer it moves, and each bounce changes its direction by a random amount. The last player standing wins.

## In the code

Functions: [`mg_ice_rink_risk`](../../config/us/names/mg_ice_rink_risk.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
