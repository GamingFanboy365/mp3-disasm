# Gate Guy

Two gates cut the board; pass one by paying its keeper 5 coins. One of the six duel maps for two players.

| Fact | Value |
|---|---|
| Story Mode rival | [Wario](../characters/wario.md) |
| Overlay (USA) | 91, `duel_gate_guy` |
| Layout file (MainFS) | 19/577 |
| Points in the layout | 39 in 3 chains |
| Belltop | space 30 |

## Spaces

| Space | Count |
|---|---|
| Basic | 15 |
| Happening | 3 |
| Mini-Game | 2 |
| Game Guy | 2 |
| Power Up | 1 |
| Reverse | 4 |

Each player also has a start space. The other points draw no space.

## What is special

- **Gates.** The keepers stand at spaces 33 and 34. A gate closes again behind you. `space_34_gate_event` (`0x80117624`)

Rules, spaces and Happenings are the same as on the other maps: see [duel rules](../gameplay/duel-rules.md).

## In the code

Functions of this map: [`duel_gate_guy`](../../config/us/names/duel_gate_guy.csv). Shared code: [`engine_duel_board`](../../config/us/names/engine_duel_board.csv).

[All duel maps](README.md)
