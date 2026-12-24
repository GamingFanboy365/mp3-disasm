# Mr. Mover

Conveyor belts that change with the turn. One of the six duel maps for two players.

| Fact | Value |
|---|---|
| Story Mode rival | [Mario](../characters/mario.md) |
| Overlay (USA) | 95, `duel_mr_mover` |
| Layout file (MainFS) | 19/581 |
| Points in the layout | 42 in 7 chains |
| Belltop | space 38 |

## Spaces

| Space | Count |
|---|---|
| Basic | 18 |
| Happening | 3 |
| Mini-Game | 2 |
| Game Guy | 2 |
| Power Up | 3 |
| Reverse | 1 |

Each player also has a start space. The other points draw no space.

## What is special

- **Belts.** A different belt model is loaded according to the turn number. `turn_begin_event` (`0x8011544C`)
- **Direction.** The belts run one way on one turn and the other way on the next.

Rules, spaces and Happenings are the same as on the other maps: see [duel rules](../gameplay/duel-rules.md).

## In the code

Functions of this map: [`duel_mr_mover`](../../config/us/names/duel_mr_mover.csv). Shared code: [`engine_duel_board`](../../config/us/names/engine_duel_board.csv).

[All duel maps](README.md)
