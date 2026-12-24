# Waluigi's Island

An island full of traps. It is the last party board of Story Mode. One of the six party boards for four players.

| Fact | Value |
|---|---|
| Story Mode prize | Mischief Star Stamp |
| Overlay (USA) | 77, `board_waluigis_island` |
| Layout file (MainFS) | 19/575 |
| Points in the layout | 154 in 22 chains |

## Spaces

| Space | Count |
|---|---|
| [Blue](../gameplay/spaces.md) | 62 |
| Red | 3 |
| Happening | 10 |
| Chance | 2 |
| Item | 9 |
| Bank | 2 |
| Battle | 5 |
| Bowser | 4 |
| Game Guy | 2 |

Counted in the layout file. 52 more points draw no space: forks, gates, shops, stars and event objects. 2 are arrows that force a way. 12 have type 8, which means the same as type 3; here it marks the main forks. What each space does is on the [spaces](../gameplay/spaces.md) page.

## Events

- **Dynamite.** A counter starts at 5 and goes down when someone lands on a ? Space beside it. At zero, players on the listed spaces lose all their coins and the counter starts again. `dynamite_event` (`0x80119748`)
- **Arrow spinner.** Jump to stop an arrow and choose one of four ways. `arrow_spinner_event` (`0x801091EC`)
- **Pipes.** Jump into one of three pipes; one of two roads after it holds a trap. `pipe_event` (`0x8011A30C`)
- **Pipe trap.** One time in two it opens and drops you into a pipe. `pipe_trap_event` (`0x8010A860`)
- **Bridges.** A Happening raises one bridge to the island and lowers the other. `bridge_event` (`0x80119E00`)
- **Changing spaces.** Nine spaces on the island with one of the banks all show the same type and change every turn, never twice to the same: Blue, Red and Item have two chances in ten each, and Bowser, Battle, Game Guy and Chance one in ten each. `random_spaces_choose_type` (`0x8011A2A0`)

The board also has an [item shop](../gameplay/item-shop.md), a [Koopa Bank](../gameplay/koopa-bank.md), [Boo](../gameplay/boo.md) and gates that need a [Skeleton Key](../items/skeleton-key.md). The star has eight possible places and never comes back to the one it has just left.

## In the code

The board's own functions are listed in [`board_waluigis_island`](../../config/us/names/board_waluigis_island.csv); turns, dice and most items are in the shared [`engine_party_board`](../../config/us/names/engine_party_board.csv). Draw the map with `tools/extract_misc.py ROM`.

[All boards](README.md)
