# Plunder Chest

Steals an item from a rival of your choice. You cannot choose which item.

| Fact | Value |
|---|---|
| Price | 10 coins |
| Sold by | Baby Bowser |
| Item number | 6 |
| Icon (MainFS) | 19/404 |

## Where it comes from

- Baby Bowser's shop, stock lists 1, 2, 4, 5
- [Item Bag](item-bag.md) from Baby Bowser: 5% to 10% for each slot
- Item Space, when Baby Bowser gives items

## Computer players

The favourite of [Peach](../characters/peach.md): with enough coins, the computer buys it 50 times in 100 when its turn on the list comes.

## Notes

Shares its code with the [Barter Box](barter-box.md).

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_plunder_chest` (`0x800E2CC4`) |
| Board overlay, Chilly Waters | `plunder_or_barter_use` (`0x801138E4`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
