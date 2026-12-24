# Bowser Phone

Sends Bowser to any player, yourself included, for a [Bowser event](../gameplay/bowser-events.md).

| Fact | Value |
|---|---|
| Price | 10 coins |
| Sold by | Baby Bowser |
| Item number | 7 |
| Icon (MainFS) | 19/405 |

## Where it comes from

- Baby Bowser's shop, stock lists 3, 4, 5
- [Item Bag](item-bag.md) from Baby Bowser: 5% to 10% for each slot
- Item Space, when Baby Bowser gives items
- [Bowser event](../gameplay/bowser-events.md)

## Notes

Bowser can also hand one out as an event.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_bowser_phone` (`0x800E2C74`) |
| Board overlay, Chilly Waters | `bowser_phone_use` (`0x801112D8`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
