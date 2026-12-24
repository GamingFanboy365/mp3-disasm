# Blowhard

A turntable in the middle sends players off in one of its directions. One of the six duel maps for two players.

| Fact | Value |
|---|---|
| Story Mode rival | [Peach](../characters/peach.md) |
| Overlay (USA) | 94, `duel_blowhard` |
| Layout file (MainFS) | 19/580 |
| Points in the layout | 38 in 13 chains |
| Belltop | space 32 |

## Spaces

| Space | Count |
|---|---|
| Basic | 13 |
| Happening | 3 |
| Mini-Game | 2 |
| Game Guy | 6 |
| Power Up | 2 |

Each player also has a start space. The other points draw no space.

## What is special

- **Turntable.** It lifts and spins the player, and the front and rear partners change places. Then you get a choice of the way. `spinner_event` (`0x801198EC`)

Rules, spaces and Happenings are the same as on the other maps: see [duel rules](../gameplay/duel-rules.md).

## In the code

Functions of this map: [`duel_blowhard`](../../config/us/names/duel_blowhard.csv). Shared code: [`engine_duel_board`](../../config/us/names/engine_duel_board.csv).

[All duel maps](README.md)
