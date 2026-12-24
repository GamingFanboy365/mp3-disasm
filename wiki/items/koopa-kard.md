# Koopa Kard

Use it as you pass the [Koopa Bank](../gameplay/koopa-bank.md) to take every coin saved there.

| Fact | Value |
|---|---|
| Price | not sold |
| Sold by | nobody |
| Item number | 15 |
| Icon (MainFS) | 19/414 |

## Where it comes from

- [Item Bag](item-bag.md) from Toad: 2% to 3% for each slot
- Item Space, as the rare reward for an honest answer to Toad
- [Hidden Block](../gameplay/hidden-blocks.md)

## Notes

Rare. You are asked at the bank.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_koopa_kard` (`0x800E3394`) |
| Board overlay, Chilly Waters | `koopa_kard_use` (`0x80112FA8`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
