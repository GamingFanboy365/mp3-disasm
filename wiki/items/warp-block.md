# Warp Block

Swaps places with another player, picked at random. Also ends a curse or a reversal.

| Fact | Value |
|---|---|
| Price | 5 coins |
| Sold by | Toad |
| Item number | 5 |
| Icon (MainFS) | 19/403 |

## Where it comes from

- Toad's shop, stock lists 1, 2, 3
- [Item Bag](item-bag.md) from Toad: 5% to 11% for each slot
- Item Space, when Toad gives items
- Item Space, when Baby Bowser gives items

## Computer players

The favourite of [Yoshi](../characters/yoshi.md): with enough coins, the computer buys it 50 times in 100 when its turn on the list comes.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_warp_block` (`0x800E2E28`) |
| Board overlay, Chilly Waters | `warp_block_use` (`0x8010F730`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
