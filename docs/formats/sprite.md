# Sprites

2D images with animations, 1752 MainFS files in the US version that satisfy the
layout below. Parser: `tools/mp3/sprite.py`. Extractor:
`tools/extract_sprites.py`. All values are big-endian and offsets count from the
start of the file.

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | u32 | frame table |
| 0x04 | u32 | animation table |
| 0x08 | u32 | texel data |
| 0x0C | u32 | palette; equals the file size when there is none |
| 0x10 | u16 | frame count |
| 0x12 | u16 | animation count |
| 0x14 | u16 | cell width |
| 0x16 | u16 | total height |
| 0x18 | u8 | flags; 0x80 = greyscale without palette |
| 0x19 | u8 | bits per pixel: 4, 8, 16 or 32 |
| 0x1A | u8 | palette colours, 0 = 256 |

The header is padded to 0x20 bytes, so the frame table is at 0x20. Two files (0/40
and 1/26) are not padded and have it at 0x1B. Everything else in them follows the
same layout.

## Frames

12 bytes each: u32 texel offset, u16 width, u16 height, u16 hotspot x, u16
hotspot y. The frames of an animation line up on their hotspots.

Texels are 4- or 8-bit palette indices, 4- or 8-bit grey when there is no palette,
RGBA5551 or RGBA8888. The palette is RGBA5551.

## Animations

The table holds one u32 per animation, the offset of its step list: u16 step
count, then 7 bytes per step:

| Type | Meaning |
|---|---|
| s16 | frame, -1 = draw nothing |
| u16 | duration in ticks; 0xFFFF holds or loops (inferred) |
| s8 | x offset (inferred) |
| s8 | y offset (inferred) |
| u8 | flags (inferred, meaning unknown) |

## Preview limits

Animated previews place each frame by its hotspot and the two step offsets. The
flags byte is ignored.
