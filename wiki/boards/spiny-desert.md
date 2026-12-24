# Spiny Desert

A hot desert where one of the two stars on show is not real. One of the six party boards for four players.

| Fact | Value |
|---|---|
| Story Mode prize | Strength Star Stamp |
| Overlay (USA) | 74, `board_spiny_desert` |
| Layout file (MainFS) | 19/572 |
| Points in the layout | 143 in 13 chains |

## Spaces

| Space | Count |
|---|---|
| [Blue](../gameplay/spaces.md) | 56 |
| Red | 6 |
| Happening | 9 |
| Chance | 3 |
| Item | 11 |
| Bank | 2 |
| Battle | 6 |
| Bowser | 5 |
| Game Guy | 2 |

Counted in the layout file. 40 more points draw no space: forks, gates, shops, stars and event objects. 2 are arrows that force a way. What each space does is on the [spaces](../gameplay/spaces.md) page.

## Events

- **Mirage.** Two stars can be seen. The false one vanishes when you reach it.
- **Quicksand.** A Happening at one of two pits pulls in everybody near it and puts them out at the other pit. `happening_event` (`0x8011A704`)
- **Cactus.** Action Time: jump over it, or be bounced across the desert. `cactus_event` (`0x80119290`)

The board also has an [item shop](../gameplay/item-shop.md), a [Koopa Bank](../gameplay/koopa-bank.md), [Boo](../gameplay/boo.md) and gates that need a [Skeleton Key](../items/skeleton-key.md). The star has eight possible places and never comes back to the one it has just left.

## In the code

The board's own functions are listed in [`board_spiny_desert`](../../config/us/names/board_spiny_desert.csv); turns, dice and most items are in the shared [`engine_party_board`](../../config/us/names/engine_party_board.csv). Draw the map with `tools/extract_misc.py ROM`.

[All boards](README.md)
