# Cellular Shopper

Calls Toad or Baby Bowser so that you can shop from any space.

| Fact | Value |
|---|---|
| Price | 5 coins |
| Sold by | Toad |
| Item number | 4 |
| Icon (MainFS) | 19/402 |

## Where it comes from

- Toad's shop, stock lists 1, 2, 3, 4
- [Item Bag](item-bag.md) from Toad: 5% to 10% for each slot
- Item Space, when Toad gives items

## Computer players

The favourite of [Daisy](../characters/daisy.md): with enough coins, the computer buys it 50 times in 100 when its turn on the list comes.

## Notes

Runs the same code as a visit to the [item shop](../gameplay/item-shop.md).

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_cellular_shopper` (`0x800E2C4C`) |
| Board overlay, Chilly Waters | `cellular_shopper_use` (`0x80111018`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
