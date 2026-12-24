# Woody Woods

A forest whose forks are ruled by arrow signs. One of the six party boards for four players.

| Fact | Value |
|---|---|
| Story Mode prize | Love Star Stamp |
| Overlay (USA) | 75, `board_woody_woods` |
| Layout file (MainFS) | 19/573 |
| Points in the layout | 144 in 15 chains |

## Spaces

| Space | Count |
|---|---|
| [Blue](../gameplay/spaces.md) | 50 |
| Red | 7 |
| Happening | 9 |
| Chance | 2 |
| Item | 13 |
| Bank | 2 |
| Battle | 5 |
| Bowser | 4 |
| Game Guy | 2 |

Counted in the layout file. 47 more points draw no space: forks, gates, shops, stars and event objects. 2 are arrows that force a way. 7 have type 8, which means the same as type 3; here it marks the main forks. What each space does is on the [spaces](../gameplay/spaces.md) page.

## Events

- **Turning signs.** Three signs decide the way at their forks. All of them turn over every turn, starting with the second. `signs_reverse_each_turn` (`0x8011A91C`)
- **Monty Mole.** Pay him 5 coins and he turns all signs at once. `mole_event` (`0x8011A5DC`)
- **Good tree.** Drops a Plus Coin Fruit (5 coins) and a Forward Fruit (another move); you get the one you catch. `good_tree_event` (`0x801183D4`)
- **Bad tree.** Drops a Minus Coin Fruit (lose 5 coins) and a Reverse Fruit (walk back). `bad_tree_event` (`0x801191B8`)
- **Sign Happenings.** A mole pops up beside a sign and flips it. `mole_sign_event` (`0x8011A4E0`)

The board also has an [item shop](../gameplay/item-shop.md), a [Koopa Bank](../gameplay/koopa-bank.md), [Boo](../gameplay/boo.md) and gates that need a [Skeleton Key](../items/skeleton-key.md). The star has eight possible places and never comes back to the one it has just left.

## In the code

The board's own functions are listed in [`board_woody_woods`](../../config/us/names/board_woody_woods.csv); turns, dice and most items are in the shared [`engine_party_board`](../../config/us/names/engine_party_board.csv). Draw the map with `tools/extract_misc.py ROM`.

[All boards](README.md)
