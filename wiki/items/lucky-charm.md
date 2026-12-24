# Lucky Charm

Sends Game Guy to a player of your choice, who must play one of his [mini-games](../minigames/README.md#game-guy).

| Fact | Value |
|---|---|
| Price | not sold |
| Sold by | nobody |
| Item number | 17 |
| Icon (MainFS) | 19/416 |

## Where it comes from

- [Item Bag](item-bag.md) from Baby Bowser: 2% to 5% for each slot
- Item Space, as the rare reward for an honest answer to Toad
- [Hidden Block](../gameplay/hidden-blocks.md)

## Notes

Rare.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_lucky_charm` (`0x800E3448`) |
| Board overlay, Chilly Waters | `lucky_charm_use` (`0x80114B80`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
