# Deep Bloober Sea

A board on the sea floor. One of the six party boards for four players.

| Fact | Value |
|---|---|
| Story Mode prize | Kindness Star Stamp |
| Overlay (USA) | 73, `board_deep_bloober_sea` |
| Layout file (MainFS) | 19/571 |
| Points in the layout | 138 in 14 chains |

## Spaces

| Space | Count |
|---|---|
| [Blue](../gameplay/spaces.md) | 44 |
| Red | 4 |
| Happening | 16 |
| Chance | 3 |
| Item | 12 |
| Bank | 2 |
| Battle | 5 |
| Bowser | 5 |
| Game Guy | 2 |

Counted in the layout file. 42 more points draw no space: forks, gates, shops, stars and event objects. 2 are arrows that force a way. What each space does is on the [spaces](../gameplay/spaces.md) page.

## Events

- **Four buttons.** At one fork you must press one of four buttons. Three are safe; the wrong one fires a torpedo that throws you off your way. `torpedo_button_event` (`0x80118480`)
- **Blown away.** Happenings at spaces 80 to 85: an arrow spins and you can be blown in one of three directions. `blow_away_event` (`0x80119DB0`)
- **Carried across.** All other Happenings: a baby Blooper has its mother carry you to the matching space on the other side. `tentacle_event` (`0x8011B038`)

The board also has an [item shop](../gameplay/item-shop.md), a [Koopa Bank](../gameplay/koopa-bank.md), [Boo](../gameplay/boo.md) and gates that need a [Skeleton Key](../items/skeleton-key.md). The star has eight possible places and never comes back to the one it has just left.

## In the code

The board's own functions are listed in [`board_deep_bloober_sea`](../../config/us/names/board_deep_bloober_sea.csv); turns, dice and most items are in the shared [`engine_party_board`](../../config/us/names/engine_party_board.csv). Draw the map with `tools/extract_misc.py ROM`.

[All boards](README.md)
