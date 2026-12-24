# Dueling Glove

Challenges a rival to a [duel mini-game](../minigames/README.md#duel) for a stake you choose.

| Fact | Value |
|---|---|
| Price | 10 coins |
| Sold by | Toad |
| Item number | 8 |
| Icon (MainFS) | 19/406 |

## Where it comes from

- Toad's shop, stock lists 4, 5
- [Item Bag](item-bag.md) from Toad: 5% to 10% for each slot
- Item Space, when Toad gives items

## Computer players

The favourite of [Wario](../characters/wario.md): with enough coins, the computer buys it 50 times in 100 when its turn on the list comes.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_dueling_glove` (`0x800E2CEC`) |

More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv).

[All items](README.md)
