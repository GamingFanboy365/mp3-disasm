# Luigi

One of the eight playable characters. The choice changes looks, voice and, on duel maps, the first partner; no difference in walking or dice was seen in the code read so far.

| Fact | Value |
|---|---|
| Character number | 1 |
| First duel partner | [Goomba](../partners/goomba.md) |
| MainFS directory | 3 |
| Main model | 3/160: 980 vertices, 400 triangles |
| Files in the directory | 3 models, 160 animations, 9 sprites |

## Story Mode

Has no stamp of his own. He stands in as the rival when the player has picked the character who would normally appear.

## Models and animations

Files 0 to 159 are the animations. Files 160 to 162 are the same model at three levels of detail. All seven characters other than Daisy follow this layout, so an animation number means the same thing for each of them.

Extract them with `tools/extract_models.py ROM -d 3` and `tools/extract_motions.py ROM -d 3 --previews`.

## In the code

The first partner comes from a table of eight bytes at `0x80101960` in the USA `engine_duel_board` overlay, read by `duel_board_opening`.

[All characters](README.md)
