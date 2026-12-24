# Poison Mushroom

The chosen player can move three spaces at most on the next turn. You can pick yourself. On a reversed player it adds to the reversal.

| Fact | Value |
|---|---|
| Price | 5 coins |
| Sold by | Baby Bowser |
| Item number | 2 |
| Icon (MainFS) | 19/400 |

## Where it comes from

- Baby Bowser's shop, stock lists 1, 2, 3
- [Item Bag](item-bag.md) from Baby Bowser: 10% to 20% for each slot
- Item Space, when Baby Bowser gives items

## Computer players

The favourite of [Waluigi](../characters/waluigi.md): with enough coins, the computer buys it 40 times in 100 when its turn on the list comes.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_poison_mushroom` (`0x800E2B4C`) |
| Board overlay, Chilly Waters | `poison_mushroom_use` (`0x80116F5C`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
