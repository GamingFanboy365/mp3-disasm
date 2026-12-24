# Boo Repellant

Works by itself: when Boo comes to steal from you he is driven off and the item is used up.

| Fact | Value |
|---|---|
| Price | 10 coins |
| Sold by | Toad |
| Item number | 12 |
| Icon (MainFS) | 19/410 |

## Where it comes from

- Toad's shop, stock lists 2, 4, 5
- [Item Bag](item-bag.md) from Toad: 5% to 10% for each slot
- Item Space, when Toad gives items

## Notes

Choosing it in the item menu does nothing.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_boo_repellant` (`0x800E3158`) |
| Board overlay, Chilly Waters | `boo_repellent_process` (`0x801127D8`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
