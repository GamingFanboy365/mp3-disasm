# Arrowhead

Two arrow figures turn at the forks. One of the six duel maps for two players.

| Fact | Value |
|---|---|
| Story Mode rival | [Yoshi](../characters/yoshi.md) |
| Overlay (USA) | 92, `duel_arrowhead` |
| Layout file (MainFS) | 19/578 |
| Points in the layout | 43 in 4 chains |
| Belltop | space 42 |

## Spaces

| Space | Count |
|---|---|
| Basic | 18 |
| Happening | 2 |
| Mini-Game | 3 |
| Game Guy | 2 |
| Power Up | 2 |
| Reverse | 2 |

Each player also has a start space. The other points draw no space.

## What is special

- **Arrow figures.** Both are built from one model and turn back after they have pointed. `arrowhead_turn` (`0x8010EB98`)

Rules, spaces and Happenings are the same as on the other maps: see [duel rules](../gameplay/duel-rules.md).

## In the code

Functions of this map: [`duel_arrowhead`](../../config/us/names/duel_arrowhead.csv). Shared code: [`engine_duel_board`](../../config/us/names/engine_duel_board.csv).

[All duel maps](README.md)
