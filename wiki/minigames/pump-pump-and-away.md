# Pump, Pump and Away

Partners pump air into a rocket; the rocket that flies higher wins.

| Fact | Value |
|---|---|
| Type | [2 vs. 2](README.md#2-vs-2) |
| Controls | A to push the pump down, B or Z to pull it up. |
| Overlay (USA) | 13, `mg_pump_pump_and_away` |
| ROM (USA) | `0x16F670`, 48,448 bytes, 155 functions |
| Files (MainFS) | directory 46 |

## Details

A push on the flash gives the most air. The best height is kept as a record.

## In the code

Functions: [`mg_pump_pump_and_away`](../../config/us/names/mg_pump_pump_and_away.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
