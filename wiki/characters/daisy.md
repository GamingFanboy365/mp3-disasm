# Daisy

One of the eight playable characters. The choice changes looks, voice and, on duel maps, the first partner; no difference in walking or dice was seen in the code read so far. Computer players also shop differently.

| Fact | Value |
|---|---|
| Character number | 7 |
| First duel partner | [Snifit](../partners/snifit.md) |
| Favourite item | [Cellular Shopper](../items/cellular-shopper.md) |
| MainFS directory | 9 |
| Main model | 9/0: 1190 vertices, 444 triangles |
| Files in the directory | 4 models, 22 animations, 14 sprites |

## Story Mode

Disputes the Beauty Stamp and is the opponent on [Backtrack](../duel-maps/backtrack.md). If the player is using Daisy, Luigi steps in.

## Models and animations

Daisy's directory is much smaller than the others: 22 animations against 160. She probably uses Peach's for the rest, since they share a body shape, but that has not been traced in the code. The directory also holds faces in Peach's skin colour that nothing uses; see [unused graphics](../../docs/unused-assets.md#faces).

Extract them with `tools/extract_models.py ROM -d 9` and `tools/extract_motions.py ROM -d 9 --previews`.

## Shopping as a computer player

The computer goes down this list. It skips what the shop does not have and what would leave it with fewer than 20 coins; for the rest it draws against the chance and takes the first hit.

| Order | Item | Chance |
|---|---|---|
| 1 | [Magic Lamp](../items/magic-lamp.md) | 80% |
| 2 | [Cellular Shopper](../items/cellular-shopper.md) | 50% |
| 3 | [Item Bag](../items/item-bag.md) | 60% |
| 4 | [Lucky Lamp](../items/lucky-lamp.md) | 20% |
| 5 | [Boo Bell](../items/boo-bell.md) | 20% |
| 6 | [Golden Mushroom](../items/golden-mushroom.md) | 30% |
| 7 | [Reverse Mushroom](../items/reverse-mushroom.md) | 20% |
| 8 | [Boo Repellant](../items/boo-repellant.md) | 30% |
| 9 | [Bowser Phone](../items/bowser-phone.md) | 10% |
| 10 | [Mushroom](../items/mushroom.md) | 30% |
| 11 | [Skeleton Key](../items/skeleton-key.md) | 20% |
| 12 | [Plunder Chest](../items/plunder-chest.md) | 10% |
| 13 | [Bowser Suit](../items/bowser-suit.md) | 10% |
| 14 | [Dueling Glove](../items/dueling-glove.md) | 10% |
| 15 | [Poison Mushroom](../items/poison-mushroom.md) | 10% |
| 16 | [Warp Block](../items/warp-block.md) | 10% |

This is the first step; more rules follow, for example to save up for the star.

## In the code

The shopping list is at `0x8011F7E0` (items) and `0x8011F880` (chances) in `board_chilly_waters`, read by `com_choose_shop_item` (`0x8011CE94`). The first partner comes from a table of eight bytes at `0x80101960` in the USA `engine_duel_board` overlay, read by `duel_board_opening`.

[All characters](README.md)
