# Skeleton Key

Opens one locked gate on the board, then is used up. You are asked at the gate; using it from the item menu only offers to throw it away.

| Fact | Value |
|---|---|
| Price | 5 coins |
| Sold by | Toad and Baby Bowser |
| Item number | 1 |
| Icon (MainFS) | 19/399 |

## Where it comes from

- Toad's shop, always in stock
- Baby Bowser's shop, always in stock
- [Item Bag](item-bag.md) from Toad: 10% to 30% for each slot
- [Item Bag](item-bag.md) from Baby Bowser: 15% to 33% for each slot
- Item Space, when Toad gives items
- Item Space, when Baby Bowser gives items
- [Hidden Block](../gameplay/hidden-blocks.md)

## Computer players

The favourite of [Luigi](../characters/luigi.md): with enough coins, the computer buys it 50 times in 100 when its turn on the list comes.

## Notes

The Whomp King in [Creepy Cavern](../boards/creepy-cavern.md) may ask for one.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_skeleton_key` (`0x800E2B24`) |
| Board overlay, Chilly Waters | `gate_event` (`0x80109AD8`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
