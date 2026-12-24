# Chilly Waters

A frozen land with a lake in the middle. One of the six party boards for four players.

| Fact | Value |
|---|---|
| Story Mode prize | Wit Star Stamp |
| Overlay (USA) | 72, `board_chilly_waters` |
| Layout file (MainFS) | 19/570 |
| Points in the layout | 148 in 17 chains |

## Spaces

| Space | Count |
|---|---|
| [Blue](../gameplay/spaces.md) | 52 |
| Red | 6 |
| Happening | 9 |
| Chance | 3 |
| Item | 11 |
| Bank | 2 |
| Battle | 6 |
| Bowser | 6 |
| Game Guy | 2 |

Counted in the layout file. 47 more points draw no space: forks, gates, shops, stars and event objects. 3 are arrows that force a way. What each space does is on the [spaces](../gameplay/spaces.md) page.

## Events

- **Cracking lake.** If two players stop on the lake at the same time the ice breaks and they run to the shore. The first one only gets a warning. `ice_space_event` (`0x8011C470`)
- **Snowball.** A Happening rolls a snowball down one of two paths. Players in the way must jump in time or lose coins. `snowball_event` (`0x8011A8D8`)
- **Snowman.** Wake him and pay 5 coins to have a snowball rolled for you. `snowman_event` (`0x8011B9A0`)
- **Slippery path.** At some spaces a player may slip and fall while walking. `ice_slip` (`0x80118308`)

The board also has an [item shop](../gameplay/item-shop.md), a [Koopa Bank](../gameplay/koopa-bank.md), [Boo](../gameplay/boo.md) and gates that need a [Skeleton Key](../items/skeleton-key.md). The star has eight possible places and never comes back to the one it has just left.

## In the code

The board's own functions are listed in [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv); turns, dice and most items are in the shared [`engine_party_board`](../../config/us/names/engine_party_board.csv). Draw the map with `tools/extract_misc.py ROM`.

[All boards](README.md)
