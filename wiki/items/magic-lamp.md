# Magic Lamp

Takes you straight to the star. Also ends a curse or a reversal. You still have to pay for the star.

| Fact | Value |
|---|---|
| Price | 20 coins |
| Sold by | Toad |
| Item number | 14 |
| Icon (MainFS) | 19/412 |

## Where it comes from

- Toad's shop, stock lists 1, 5
- [Item Bag](item-bag.md) from Toad: 5% to 12% for each slot
- Item Space, when Toad gives items
- [Hidden Block](../gameplay/hidden-blocks.md)

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_magic_lamp` (`0x800E3284`) |
| Board overlay, Chilly Waters | `magic_lamp_use` (`0x8010F2FC`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
