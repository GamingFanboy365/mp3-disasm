# Creepy Cavern

A cave with a mine railway. One of the six party boards for four players.

| Fact | Value |
|---|---|
| Story Mode prize | Courage Star Stamp |
| Overlay (USA) | 76, `board_creepy_cavern` |
| Layout file (MainFS) | 19/574 |
| Points in the layout | 152 in 17 chains |

## Spaces

| Space | Count |
|---|---|
| [Blue](../gameplay/spaces.md) | 51 |
| Red | 6 |
| Happening | 14 |
| Chance | 2 |
| Item | 10 |
| Bank | 2 |
| Battle | 5 |
| Bowser | 4 |
| Game Guy | 2 |

Counted in the layout file. 49 more points draw no space: forks, gates, shops, stars and event objects. 6 are arrows that force a way. What each space does is on the [spaces](../gameplay/spaces.md) page.

## Events

- **Whomp King.** He lies across one of two ways and moves for an item he names: 6 times in 10 a Skeleton Key, 2 in 10 a Mushroom and 2 in 10 a Poison Mushroom. `whomp_king_event` (`0x801184C0`)
- **Whomp turn.** A Happening makes him roll over and block the other way. `whomp_turn_event` (`0x80118BBC`)
- **Mine car ride.** For 5 coins you can ride to the other stop. You must jump on in time. `mine_car_event` (`0x8011AEA4`)
- **Runaway car.** A Happening sends the car down the track, and players on it have to run. `mine_car_run` (`0x8011BC40`)

The board also has an [item shop](../gameplay/item-shop.md), a [Koopa Bank](../gameplay/koopa-bank.md), [Boo](../gameplay/boo.md) and gates that need a [Skeleton Key](../items/skeleton-key.md). The star has eight possible places and never comes back to the one it has just left.

## In the code

The board's own functions are listed in [`board_creepy_cavern`](../../config/us/names/board_creepy_cavern.csv); turns, dice and most items are in the shared [`engine_party_board`](../../config/us/names/engine_party_board.csv). Draw the map with `tools/extract_misc.py ROM`.

[All boards](README.md)
