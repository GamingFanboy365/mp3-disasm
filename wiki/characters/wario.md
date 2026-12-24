# Wario

One of the eight playable characters. The choice changes looks, voice and, on duel maps, the first partner; no difference in walking or dice was seen in the code read so far. Computer players also shop differently.

| Fact | Value |
|---|---|
| Character number | 4 |
| First duel partner | [Bob-omb](../partners/bob-omb.md) |
| Favourite item | [Dueling Glove](../items/dueling-glove.md) |
| MainFS directory | 5 |
| Main model | 5/160: 981 vertices, 403 triangles |
| Files in the directory | 3 models, 160 animations, 9 sprites |

## Story Mode

Disputes the Wit Stamp and is the opponent on [Gate Guy](../duel-maps/gate-guy.md). If the player is using Wario, Luigi steps in.

## Models and animations

Files 0 to 159 are the animations. Files 160 to 162 are the same model at three levels of detail. All seven characters other than Daisy follow this layout, so an animation number means the same thing for each of them.

Extract them with `tools/extract_models.py ROM -d 5` and `tools/extract_motions.py ROM -d 5 --previews`.

## Shopping as a computer player

The computer goes down this list. It skips what the shop does not have and what would leave it with fewer than 20 coins; for the rest it draws against the chance and takes the first hit.

| Order | Item | Chance |
|---|---|---|
| 1 | [Magic Lamp](../items/magic-lamp.md) | 90% |
| 2 | [Dueling Glove](../items/dueling-glove.md) | 50% |
| 3 | [Bowser Suit](../items/bowser-suit.md) | 30% |
| 4 | [Boo Bell](../items/boo-bell.md) | 30% |
| 5 | [Golden Mushroom](../items/golden-mushroom.md) | 30% |
| 6 | [Item Bag](../items/item-bag.md) | 20% |
| 7 | [Plunder Chest](../items/plunder-chest.md) | 20% |
| 8 | [Bowser Phone](../items/bowser-phone.md) | 20% |
| 9 | [Boo Repellant](../items/boo-repellant.md) | 10% |
| 10 | [Mushroom](../items/mushroom.md) | 30% |
| 11 | [Lucky Lamp](../items/lucky-lamp.md) | 10% |
| 12 | [Reverse Mushroom](../items/reverse-mushroom.md) | 10% |
| 13 | [Cellular Shopper](../items/cellular-shopper.md) | 10% |
| 14 | [Poison Mushroom](../items/poison-mushroom.md) | 10% |
| 15 | [Warp Block](../items/warp-block.md) | 10% |
| 16 | [Skeleton Key](../items/skeleton-key.md) | 10% |

This is the first step; more rules follow, for example to save up for the star.

## In the code

The shopping list is at `0x8011F7E0` (items) and `0x8011F880` (chances) in `board_chilly_waters`, read by `com_choose_shop_item` (`0x8011CE94`). The first partner comes from a table of eight bytes at `0x80101960` in the USA `engine_duel_board` overlay, read by `duel_board_opening`.

[All characters](README.md)
