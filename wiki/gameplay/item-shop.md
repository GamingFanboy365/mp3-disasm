# Item shop

Two shops stand on every party board. When you pass one, or call one with a [Cellular Shopper](../items/cellular-shopper.md), either Toad or Baby Bowser serves you. For a visit on the board the code draws a number: about 2 times in 3 it is Toad and 1 in 3 Baby Bowser.

You are turned away with fewer than 5 coins or with three items.

## Stock

Each keeper has five stock lists.

**Toad**

| Item | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| [Mushroom](../items/mushroom.md) | x | x | x | x | x |
| [Skeleton Key](../items/skeleton-key.md) | x | x | x | x | x |
| [Cellular Shopper](../items/cellular-shopper.md) | x | x | x | x |  |
| [Warp Block](../items/warp-block.md) | x | x | x |  |  |
| [Dueling Glove](../items/dueling-glove.md) |  |  |  | x | x |
| [Golden Mushroom](../items/golden-mushroom.md) | x | x | x | x | x |
| [Boo Repellant](../items/boo-repellant.md) |  | x |  | x | x |
| [Magic Lamp](../items/magic-lamp.md) | x |  |  |  | x |
| [Item Bag](../items/item-bag.md) | x | x | x | x | x |

**Baby Bowser**

| Item | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| [Skeleton Key](../items/skeleton-key.md) | x | x | x | x | x |
| [Poison Mushroom](../items/poison-mushroom.md) | x | x | x |  |  |
| [Reverse Mushroom](../items/reverse-mushroom.md) | x | x | x | x | x |
| [Plunder Chest](../items/plunder-chest.md) | x | x |  | x | x |
| [Bowser Phone](../items/bowser-phone.md) |  |  | x | x | x |
| [Lucky Lamp](../items/lucky-lamp.md) |  | x |  | x | x |
| [Boo Bell](../items/boo-bell.md) | x |  |  |  | x |
| [Bowser Suit](../items/bowser-suit.md) | x | x | x | x |  |
| [Item Bag](../items/item-bag.md) | x | x | x | x | x |

The list depends on the phase of the game and on your place:

| Phase | 1st | 2nd | 3rd | 4th |
|---|---|---|---|---|
| Early | 1 | 1 | 1 | 1 |
| Middle | 2 | 1 | 1 | 1 |
| Late | 3 | 4 | 5 | 5 |

So in the late phase the leader finds the shortest list, without the items that take a star or move it.

## Game phase

Several tables in the game use a phase. It depends on the turn and on how long the game is:

| Turns in the game | Middle from turn | Late from turn |
|---|---|---|
| 10 | 4 | 7 |
| 15 | 6 | 11 |
| 20 | 6 | 16 |
| 25 | 9 | 17 |
| 30 | 11 | 21 |
| 35 | 11 | 21 |
| 40 | 14 | 27 |
| 45 | 16 | 31 |
| 50 | 16 | 36 |

## In the code

`shop_event` (`0x8010B65C`) in `board_chilly_waters`, with copies in the other five boards. Tables: `0x8011E088` picks the list, `0x8011E0A0` holds the lists and `0x80100F94` in `engine_party_board` the prices. The phase is `game_phase_get` (`0x800FB578`) with the table at `0x80101DE8`.

[Items](../items/README.md) | [Wiki index](../README.md)
