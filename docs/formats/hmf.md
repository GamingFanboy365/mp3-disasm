# HMF models

1197 MainFS files in the US version. Parser: `tools/mp3/hmf.py`. Renderer:
`tools/mp3/render.py`. Extractor: `tools/extract_models.py`. The game's loader
starts at `0x8000F0A0` (US). All values are big-endian.

*Inferred* marks fields read from the data only, not confirmed in the code.

## Container

IFF: `FORM`, u32 size, `HBIN`, then chunks of char[4] tag, u32 length and data.
The next chunk starts at an even offset.

| Chunk | US count | Content |
|---|---|---|
| `MODE` | 1197 | 32 bytes. Bit 1 of the word at 4 sets a flag, and the byte at `0x14` selects the rotation order; it is `0x45` in every model |
| `OBJ1` | 1197 | scene nodes |
| `COL1` | 1197 | colours |
| `MAT1` | 1197 | materials |
| `ATR1` | 1113 | texture attributes |
| `VTX1` | 1197 | vertices |
| `FAC1` | 1197 | faces |
| `BMP1` | 2365 | textures |
| `PAL1` | 2005 | palettes |
| `SKL1` | 388 | skeletons |
| `STRG` | 1197 | object names |
| `MTN1`, `DISP`, `MAP1` | 1962, 111, 28 | see [motion.md](motion.md) |

## OBJ1

u16 count, u16 1, then nodes: u16 size (of what follows), u8 kind, u16 index and
data by kind. The first node is the root. *TRS* is nine floats: position,
rotation in degrees, scale.

| Kind | US count | Data |
|---|---|---|
| 0x3D group | 2969 | u16 child count, u16 children[], TRS, 12 bytes |
| 0x3A mesh | 4057 | u8 0x36, u16 first face, u16 face count, TRS, 12 zero bytes, sometimes 5 more |
| 0x10 skeleton | 388 | u16 `SKL1` id, TRS |
| 0x61 point | 3591 | TRS; camera eye, interest and up points, going by their names |
| 0x3E | 328 | none |
| 0x5D camera | 11 | read by the game, not by our tools |
| 0x3B light | 1 | read by the game, not by our tools |

A node's matrix is T · Rz · Ry · Rx · S. This order is inferred from models that
assemble correctly.

## SKL1

u16 id, u8 bone count, then 56 bytes per bone:

| Offset | Type | Meaning |
|---|---|---|
| 0 | u8 | 1 |
| 1 | u16 | object index attached to the bone |
| 3 | f32[9] | TRS |
| 39 | | 12 zero bytes |
| 51 | u16 | 0-8, meaning unknown |
| 53 | u16 | number of child bones |
| 55 | u8 | 0x1C |

Bones are stored in pre-order. A skeleton may have several roots; 57 do.

## VTX1

u16 count, u16 1, f32 scale, then per vertex s16 xyz and s8 normal xyz (÷127).
Positions are multiplied by the scale.

## FAC1

u16 count, u16 3, 4 bytes, then faces:

| Kind | Corners | Corner data |
|---|---|---|
| 0x16 | 3 | u16 vertex, s16 colour, f32 u, f32 v |
| 0x35 | 4 | the same |
| 0x30 | 2 (line) | u16 vertex, s16 colour |

After the corners: s16 material, s16 `ATR1` index (not for lines), u8 flags. A
colour of -1 means none. Flags are 0x36 for lit and 0x37 for vertex-coloured
faces (inferred).

## COL1, MAT1, ATR1

- `COL1`: u16 count, RGBA8[].
- `MAT1`: u16 count, then 12 bytes: u16 ambient, diffuse and specular colour
  indices, f32 shininess (mostly 50), u16 0-3 (unknown). The roles are inferred.
- `ATR1`: u16 count, then 13 bytes: `00 0B 2A FF FF`, u8 wrap S, u8 wrap T,
  `2F 2F` (filters, inferred), u8 1, u16 `BMP1` id, u8 0.

Wrap modes: 0x2C mirror, 0x2D repeat, 0x2E clamp. These were settled from the
data. Textures used with 0x2D have opposite edges that match (median difference
about 4 levels, against 67 to 115 for 0x2C) and UVs up to 20; with 0x2E, 90% of the
UVs lie within 0..1.

## PAL1 and BMP1

`PAL1`: u16 id, u16 count, RGBA8[count].

`BMP1`: u16 id, u16 format, u8 bits, u16 width, u16 height, then:

| Format | Meaning | Rest |
|---|---|---|
| 0x128, 0x228 | indexed | u16 palette id, u16 0, u32 size, texels at 17 |
| 0x124 | intensity | u32 size, texels at 13 |
| 0x125 | intensity and alpha | the same |
| 0x127 | RGBA, 16 or 32 bit | the same |

Format 0x128 is 4 bits per pixel when the data is shorter than width × height,
otherwise 8. For 0x228 (about ten textures) the bits field gives the colour
count: up to 16 is 4 bits per pixel. It has extra data at the end whose purpose is
unknown.

## STRG

u16 count, u8 lengths[count], then the names without terminators.

## Preview limits

Previews are orthographic with one fixed light. They ignore cameras, fog,
combiner modes and the specular colour. Lines are drawn one pixel wide.

Three models cannot be seen at rest: 0/128 and 11/42 are transparent and 23/54, a
shadow in the shape of a star, is squashed flat. Their own `MTN1` motion brings
them in, so the preview shows the frame in which most of the model is visible.
