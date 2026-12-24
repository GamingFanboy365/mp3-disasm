# Item Bag

Fills your free item slots with random items. The odds follow the shop that sold it.

| Fact | Value |
|---|---|
| Price | 30 coins |
| Sold by | Toad and Baby Bowser |
| Item number | 19 |
| Icon (MainFS) | 19/413 |

## Where it comes from

- Both shops, always in stock

## Odds

Each free slot is drawn by itself. Which column applies depends on the phase and on your place, as shown below the tables. Percentages:

**From Toad**

| Item | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| [Mushroom](mushroom.md) | 25 | 30 | 25 | 20 | 15 |
| [Skeleton Key](skeleton-key.md) | 30 | 20 | 20 | 15 | 10 |
| [Cellular Shopper](cellular-shopper.md) | 10 | 10 | 7 | 5 | 5 |
| [Warp Block](warp-block.md) | 11 | 10 | 10 | 5 | 10 |
| [Dueling Glove](dueling-glove.md) | 5 | 5 | 5 | 10 | 5 |
| [Golden Mushroom](golden-mushroom.md) | 5 | 10 | 15 | 20 | 25 |
| [Boo Repellant](boo-repellant.md) | 5 | 5 | 6 | 10 | 10 |
| [Magic Lamp](magic-lamp.md) | 5 | 5 | 7 | 10 | 12 |
| [Koopa Kard](koopa-kard.md) | 2 | 2 | 2 | 2 | 3 |
| [Barter Box](barter-box.md) | 2 | 3 | 3 | 3 | 5 |

**From Baby Bowser**

| Item | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| [Skeleton Key](skeleton-key.md) | 33 | 25 | 20 | 15 | 15 |
| [Poison Mushroom](poison-mushroom.md) | 20 | 15 | 18 | 20 | 10 |
| [Reverse Mushroom](reverse-mushroom.md) | 15 | 15 | 20 | 20 | 20 |
| [Plunder Chest](plunder-chest.md) | 5 | 8 | 10 | 10 | 10 |
| [Bowser Phone](bowser-phone.md) | 5 | 10 | 7 | 7 | 10 |
| [Lucky Lamp](lucky-lamp.md) | 5 | 8 | 7 | 7 | 10 |
| [Bowser Suit](bowser-suit.md) | 10 | 10 | 8 | 6 | 5 |
| [Boo Bell](boo-bell.md) | 5 | 7 | 8 | 12 | 15 |
| [Lucky Charm](lucky-charm.md) | 2 | 2 | 2 | 3 | 5 |

Which column is used, by [game phase](../gameplay/item-shop.md#game-phase) and place:

| Phase | 1st | 2nd | 3rd | 4th |
|---|---|---|---|---|
| Early | 1 | 1 | 2 | 2 |
| Middle | 2 | 3 | 3 | 4 |
| Late | 3 | 4 | 4 | 5 |

Tables: `0x8011E0E8` (column), `0x8011E100` (odds) and `0x8011E164` (items) in the USA `board_chilly_waters` overlay. The other five boards hold the same data.

## Notes

Never carried: it is opened in the shop.

## In the code

| Part | Function (USA) |
|---|---|
| Board overlay, Chilly Waters | `shop_event` (`0x8010B65C`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
