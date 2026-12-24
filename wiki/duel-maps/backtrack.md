# Backtrack

Arrows set the direction in which both players walk. One of the six duel maps for two players.

| Fact | Value |
|---|---|
| Story Mode rival | [Daisy](../characters/daisy.md) |
| Overlay (USA) | 96, `duel_backtrack` |
| Layout file (MainFS) | 19/582 |
| Points in the layout | 34 in 1 chain |
| Belltop | space 23 |

## Spaces

| Space | Count |
|---|---|
| Basic | 8 |
| Happening | 2 |
| Mini-Game | 2 |
| Game Guy | 2 |
| Power Up | 2 |
| Reverse | 5 |

Each player also has a start space. The other points draw no space.

## What is special

- **Turning arrows.** A Happening flips the five arrows, and both players and their partners turn round. `backtrack_event` (`0x80114174`)
- **Happenings.** On this map a Happening always turns the arrows.

Rules, spaces and Happenings are the same as on the other maps: see [duel rules](../gameplay/duel-rules.md).

## In the code

Functions of this map: [`duel_backtrack`](../../config/us/names/duel_backtrack.csv). Shared code: [`engine_duel_board`](../../config/us/names/engine_duel_board.csv).

[All duel maps](README.md)
