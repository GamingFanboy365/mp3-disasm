# Crazy Cogs

Three players stand on a turning cog and dodge Bullet Bills while the fourth controls the way it spins.

| Fact | Value |
|---|---|
| Type | [1 vs. 3](README.md#1-vs-3) |
| Controls | Solo: stick to spin the cog. Others: stick to move. |
| Overlay (USA) | 5, `mg_crazy_cogs` |
| ROM (USA) | `0x131C10`, 24,560 bytes, 76 functions |
| Files (MainFS) | directory 38 |

## Details

The team wins if even one of the three is still standing at the end. The floor height is worked out from the distance to the centre of the two cogs.

## In the code

Functions: [`mg_crazy_cogs`](../../config/us/names/mg_crazy_cogs.csv). Shared mini-game code: [`engine_minigame`](../../config/us/names/engine_minigame.csv).

[All mini-games](README.md)
