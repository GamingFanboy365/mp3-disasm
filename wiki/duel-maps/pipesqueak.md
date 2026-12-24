# Pipesqueak

Four pipes link the corners of the board. One of the six duel maps for two players.

| Fact | Value |
|---|---|
| Story Mode rival | [Donkey Kong](../characters/donkey-kong.md) |
| Overlay (USA) | 93, `duel_pipesqueak` |
| Layout file (MainFS) | 19/579 |
| Points in the layout | 39 in 1 chain |
| Belltop | space 38 |

## Spaces

| Space | Count |
|---|---|
| Basic | 13 |
| Happening | 2 |
| Mini-Game | 1 |
| Game Guy | 2 |
| Power Up | 1 |
| Reverse | 4 |

Each player also has a start space. The other points draw no space.

## What is special

- **Pipes.** At each you may walk on or jump in. You come out of one of the other pipes at random, with your partners. `pipe_travel` (`0x80116000`)

Rules, spaces and Happenings are the same as on the other maps: see [duel rules](../gameplay/duel-rules.md).

## In the code

Functions of this map: [`duel_pipesqueak`](../../config/us/names/duel_pipesqueak.csv). Shared code: [`engine_duel_board`](../../config/us/names/engine_duel_board.csv).

[All duel maps](README.md)
