# Barter Box

Swaps all your items for all the items of a rival.

| Fact | Value |
|---|---|
| Price | not sold |
| Sold by | nobody |
| Item number | 16 |
| Icon (MainFS) | 19/415 |

## Where it comes from

- [Item Bag](item-bag.md) from Toad: 2% to 5% for each slot
- Item Space, as the rare reward for an honest answer to Toad
- [Hidden Block](../gameplay/hidden-blocks.md)

## Notes

Rare.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_barter_box` (`0x800E3420`) |
| Board overlay, Chilly Waters | `plunder_or_barter_use` (`0x801138E4`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
