# HVQ-MPS 1.1 pictures

Hudson's vector-quantised still format. Mario Party 3 uses it for the 3D-scene
backgrounds and for the small minigame pictures. Everything here was read out
of the US main segment; the decoder in `tools/mp3/hvq.py` follows the same steps.

    tools/extract_backgrounds.py baserom.us.z64 -o build/us/assets/backgrounds

| Routine (US) | Role |
|---|---|
| `0x80069E68` | codebook setup: magic check, Huffman trees, basis nest |
| `0x800698E8` | picture setup: block types and DC planes |
| `0x800694D0`, `0x80068ECC` | row driver, one row of MCUs |
| `0x80066A44` | reconstruct one 4x4 block |
| `0x800677B8`, `0x80067D50` | colour conversion, 4:2:2 and 4:2:0 |
| `0x8006A370` | reciprocal and clamp tables |

## Where the pictures are

**HVQ filesystem.** ROM offset US `0x128CC60`, EU `0x1273E80`, JP `0x1287380`,
prototype `0x128D900`. It is `u32 count; u32 offset[count]` with a final
end-marker entry, so 36 entries hold 35 backgrounds. Each background is another
table of the same shape: entry 0 info, entry 1 codebook, then one entry per
tile, then an end marker.

Info entry (0x3C bytes):

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | u32 x2 | tile width, height (64, 48) |
| 0x08 | u32 x2 | columns, rows |
| 0x10 | f32 x11 | camera. Values fit fov, scale, eye xyz, target xyz, up xyz (inferred, not traced) |

Tiles run left to right, **bottom row first**. Grids in use are 5x5 (320x240),
14x14 (896x672) and 18x18 (1152x864).

**MainFS directory 23** has 78 more pictures of 128x96. Each is a picture file
immediately followed by its codebook file (72/73, 74/75, ... 226/227).

## Codebook file

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | char[16] | `HVQ-MPS 1.1` |
| 0x10 | u32 | file size |
| 0x14 | u16 x2 | picture width, height |
| 0x18 | u8 x2 | chroma subsampling, horizontal and vertical (2,1 in the HVQ filesystem; 2,2 in MainFS) |
| 0x1A | u8 | high nibble: DC shift. Low nibble `k`: basis precision is `12 - k` bits |
| 0x1B | u8 | nest orientation: 0 = 70 wide, 38 high; otherwise swapped |
| 0x1C | u32 x4 | offsets of the block-type, DC, scale and nest Huffman trees |

Every bitstream is `u32 size` followed by big-endian 32-bit words read MSB first.
A tree is stored in pre-order: bit 1 is an internal node (0-branch first), bit 0
is a leaf followed by its 8-bit value. Leaf values are unsigned for block types,
and signed and shifted left for DC (by the DC shift), scale (by 2) and nest (by 4).

The nest tree's stream continues with 70*38 symbols. Their running sum, modulo
256, fills the **nest**, a small texture from which all basis patterns are cut.

## Picture

An optional `HVQS` tag (present in the HVQ filesystem only) and then twelve u32,
with all offsets counted from the first of them:

| Offset | Stream |
|---|---|
| 0x00 | size |
| 0x04, 0x08 | block types: luma; chroma (low nibble U, high nibble V) |
| 0x0C, 0x10, 0x14 | DC of Y, U, V |
| 0x18, 0x1C, 0x20 | scales of Y, U, V |
| 0x24, 0x28, 0x2C | raw bytes of Y, U, V (not Huffman coded) |

**DC.** One byte per 4x4 block. A delta that decodes to the smallest or largest
codable value is an escape: keep adding symbols until one is neither. The first
row predicts from the left. Later rows start from the block above, then predict
from `(above-right + left) >> 1`.

**Blocks** are visited one MCU at a time (`hs*vs` luma, one U, one V):

| Type | Reconstruction |
|---|---|
| 0 | smooth. Blended from its own DC and the four neighbours' DC. A neighbour outside the picture or not of type 0 counts as equal to the block itself |
| 1-7 | DC plus that many basis patterns (the shipped pictures use 1, 2 and 3) |
| 8 | 16 literal samples from the raw stream |

Each basis pattern is a u16 from the raw stream plus one scale symbol:

    bits 0-5    nest position, long axis
    bits 6-10   nest position, short axis
    bit 11, 12  sample every second texel on the long / short axis
    bits 13-14  added to the scale
    bit 15      negate

The 4x4 cut has its mean removed and is multiplied by
`(4096 / peak) * (running scale + bits 13-14)`. The running scale starts at 0 for
every block and accumulates the scale symbols. The sum of DC and patterns is
rounded and shifted down by the basis precision.

**Colour**, with U and V centred on 0, output as RGBA5551:

    R = Y + 90/64 V        G = Y - 22/64 U - 46/64 V        B = Y + 113/64 U

## Contents

Indices are the same in all four ROMs, and so is every decoded picture.

| Index | Picture |
|---|---|
| 0, 1, 2 | spotlight, night sky, Bowser hall |
| 3-20 | six boards, three each: map, entrance sign, dimmed route map |
| 21, 22 | tutorial-style board and its sign |
| 23 | character line-up |
| 24-30 | duel boards |
| 31 | blue space |
| 32-34 | Peach's Castle: front, close-up, storybook version |

## Unused content

* **Backgrounds: none found.** All 35 indices reach a loader in the US version,
  either as a literal argument or through an index table.
* **"Now Printing" picture**, MainFS 23/208: red text on white, a stand-in for a
  missing screenshot. It is not orphaned data. Entry 64 of the minigame table
  (`0x800A6D40`, 0x14-byte entries, picture index in the low 11 bits of the
  halfword at +6) points at it, and that entry reuses the text IDs of entry 0.
  Whether the game can ever display it has not been checked.
* Of the other 77 pictures, 72 have their own entry in that table. 132, 134, 190, 222
  and 224 do not; they look like variants following 130, 186
  and 220, because the loader at `0x80107F0C` (overlay 104) adds `2 * variant`.

## Verification

For all 4,115 pictures in each ROM (4,037 tiles and 78 previews), the raw-stream
sizes equal what the block types call for, allowing for word padding.
The decoder has not been compared pixel for pixel with the console's framebuffer.
