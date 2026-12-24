# Wacky Watch

Sets the game to five turns left, whether that is sooner or later than before.

| Fact | Value |
|---|---|
| Price | not sold |
| Sold by | nobody |
| Item number | 18 |
| Icon (MainFS) | 19/417 |

## Where it comes from

- Item Space, as the rare reward for an honest answer to Toad
- [Hidden Block](../gameplay/hidden-blocks.md)

## Notes

Rare. The honesty reward of Toad gives it only once per game.

## In the code

| Part | Function (USA) |
|---|---|
| Item menu | `item_use_wacky_watch` (`0x800E3470`) |
| Board overlay, Chilly Waters | `wacky_watch_use` (`0x80115B80`) |

Each board has its own copy of the board function, at another address. More names: [`engine_party_board`](../../config/us/names/engine_party_board.csv), [`board_chilly_waters`](../../config/us/names/board_chilly_waters.csv).

[All items](README.md)
