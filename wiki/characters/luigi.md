# Luigi

One of the eight playable characters. The choice changes looks, voice and, on duel maps, the first partner; no difference in walking or dice was seen in the code read so far. Computer players also shop differently.

| Fact | Value |
|---|---|
| Character number | 1 |
| First duel partner | [Goomba](../partners/goomba.md) |
| Favourite item | [Skeleton Key](../items/skeleton-key.md) |
| MainFS directory | 3 |
| Main model | 3/160: 980 vertices, 400 triangles |
| Files in the directory | 3 models, 160 animations, 9 sprites |

## Story Mode

Has no stamp of his own. He stands in as the rival when the player has picked the character who would normally appear.

## Models and animations

Files 0 to 159 are the animations. Files 160 to 162 are the same model at three levels of detail. All seven characters other than Daisy follow this layout, so an animation number means the same thing for each of them.

Extract them with `tools/extract_models.py ROM -d 3` and `tools/extract_motions.py ROM -d 3 --previews`.

## Shopping as a computer player

The computer goes down this list. It skips what the shop does not have and what would leave it with fewer than 20 coins; for the rest it draws against the chance and takes the first hit.

| Order | Item | Chance |
|---|---|---|
| 1 | [Magic Lamp](../items/magic-lamp.md) | 80% |
| 2 | [Skeleton Key](../items/skeleton-key.md) | 50% |
| 3 | [Boo Bell](../items/boo-bell.md) | 20% |
| 4 | [Golden Mushroom](../items/golden-mushroom.md) | 20% |
| 5 | [Item Bag](../items/item-bag.md) | 20% |
| 6 | [Boo Repellant](../items/boo-repellant.md) | 10% |
| 7 | [Mushroom](../items/mushroom.md) | 20% |
| 8 | [Plunder Chest](../items/plunder-chest.md) | 10% |
| 9 | [Lucky Lamp](../items/lucky-lamp.md) | 10% |
| 10 | [Reverse Mushroom](../items/reverse-mushroom.md) | 10% |
| 11 | [Bowser Suit](../items/bowser-suit.md) | 20% |
| 12 | [Cellular Shopper](../items/cellular-shopper.md) | 10% |
| 13 | [Dueling Glove](../items/dueling-glove.md) | 10% |
| 14 | [Bowser Phone](../items/bowser-phone.md) | 10% |
| 15 | [Poison Mushroom](../items/poison-mushroom.md) | 10% |
| 16 | [Warp Block](../items/warp-block.md) | 0% |

This is the first step; more rules follow, for example to save up for the star.

## In the code

The shopping list is at `0x8011F7E0` (items) and `0x8011F880` (chances) in `board_chilly_waters`, read by `com_choose_shop_item` (`0x8011CE94`). The first partner comes from a table of eight bytes at `0x80101960` in the USA `engine_duel_board` overlay, read by `duel_board_opening`.

[All characters](README.md)
