# Reverse Mushroom

The chosen player walks backwards on the next turn. You can pick yourself. On a cursed player it adds to the curse.

| Fact | Value |
|---|---|
| Price | 5 coins |
| Sold by | Baby Bowser |
| Item number | 3 |
| Icon (MainFS) | 19/401 |

## Where it comes from

- Baby Bowser's shop, always in stock
- [Item Bag](item-bag.md) from Baby Bowser: 15% to 20% for each slot
- Item Space, when Baby Bowser gives items

## Computer players

The favourite of [Donkey Kong](../characters/donkey-kong.md): with enough coins, the computer buys it 50 times in 100 when its turn on the list comes.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_reverse_mushroom` (`0x800E2BCC`) |
| Board overlay, Chilly Waters | `reverse_mushroom_use` (`0x801177DC`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
