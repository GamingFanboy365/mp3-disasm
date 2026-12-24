# Daisy

One of the eight playable characters. The choice changes looks, voice and, on duel maps, the first partner; no difference in walking or dice was seen in the code read so far.

| Fact | Value |
|---|---|
| Character number | 7 |
| First duel partner | [Snifit](../partners/snifit.md) |
| MainFS directory | 9 |
| Main model | 9/0: 1190 vertices, 444 triangles |
| Files in the directory | 4 models, 22 animations, 14 sprites |

## Story Mode

Disputes the Beauty Stamp and is the opponent on [Backtrack](../duel-maps/backtrack.md). If the player is using Daisy, Luigi steps in.

## Models and animations

Daisy's directory is much smaller than the others: 22 animations against 160. She probably uses Peach's for the rest, since they share a body shape, but that has not been traced in the code. The directory also holds faces in Peach's skin colour that nothing uses; see [unused graphics](../../docs/unused-assets.md#faces).

Extract them with `tools/extract_models.py ROM -d 9` and `tools/extract_motions.py ROM -d 9 --previews`.

## In the code

The first partner comes from a table of eight bytes at `0x80101960` in the USA `engine_duel_board` overlay, read by `duel_board_opening`.

[All characters](README.md)
