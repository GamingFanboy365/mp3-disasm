# Lucky Lamp

Moves the star to another place on the board.

| Fact | Value |
|---|---|
| Price | 10 coins |
| Sold by | Baby Bowser |
| Item number | 9 |
| Icon (MainFS) | 19/407 |

## Where it comes from

- Baby Bowser's shop, stock lists 2, 4, 5
- [Item Bag](item-bag.md) from Baby Bowser: 5% to 10% for each slot
- Item Space, when Baby Bowser gives items

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_lucky_lamp` (`0x800E2C9C`) |
| Board overlay, Chilly Waters | `lucky_lamp_use` (`0x80111678`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
