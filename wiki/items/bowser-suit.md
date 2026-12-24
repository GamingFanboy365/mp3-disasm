# Bowser Suit

For one turn, every player you pass gives you up to 20 coins.

| Fact | Value |
|---|---|
| Price | 10 coins |
| Sold by | Baby Bowser |
| Item number | 13 |
| Icon (MainFS) | 19/411 |

## Where it comes from

- Baby Bowser's shop, stock lists 1, 2, 3, 4
- [Item Bag](item-bag.md) from Baby Bowser: 5% to 10% for each slot
- Item Space, when Baby Bowser gives items
- [Bowser event](../gameplay/bowser-events.md)

## Notes

Bowser can also hand one out as an event.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_bowser_suit` (`0x800E31E4`) |
| Board overlay, Chilly Waters | `bowser_suit_wear` (`0x8011093C`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
