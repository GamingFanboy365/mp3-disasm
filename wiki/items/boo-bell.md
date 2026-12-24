# Boo Bell

Calls [Boo](../gameplay/boo.md) to you so that he can steal from a rival.

| Fact | Value |
|---|---|
| Price | 15 coins |
| Sold by | Baby Bowser |
| Item number | 11 |
| Icon (MainFS) | 19/409 |

## Where it comes from

- Baby Bowser's shop, stock lists 1, 5
- [Item Bag](item-bag.md) from Baby Bowser: 5% to 15% for each slot
- Item Space, when Baby Bowser gives items

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_boo_bell` (`0x800E3074`) |
| Board overlay, Chilly Waters | `boo_event` (`0x8010DE7C`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
