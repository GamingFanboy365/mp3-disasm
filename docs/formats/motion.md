# Motion formats

Parser and evaluator: `tools/mp3/motion.py`. Extractor: `tools/extract_motions.py`.
All values are big-endian. Function addresses are for the US version.

| Container | Where | US count |
|---|---|---|
| `MTNX` | MainFS files, one motion each | 1589 |
| `MTSK` | MainFS files, an `MTNX` plus a `SKNX` vertex animation | 7 |
| `MTN1` | chunks inside HMF models | 1962 in 403 models |
| `DISP` | chunks inside HMF models, shapes for `MTN1` morphs | 111 in 2 models |

The European, Japanese and prototype ROMs hold the same counts, except that one
Japanese model has no `MTN1` (402 models).

Motions run at one key unit per frame. A motion does not name its model.

## MTNX

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | char[4] | `MTNX` |
| 0x04 | u32 | size of everything after this field |
| 0x08 | u8 | 0 |
| 0x09 | u8 | track count *n* |
| 0x0A | u16 | length in frames |
| 0x0C | u32 | offset of the track type table (*n* bytes, always 0x0D) |
| 0x10 | u32 | offset of the key time pool (u16) |
| 0x14 | u32 | offset of the key value pool (f32) |
| 0x18 | u32[n] | offsets of the track records |

Offsets count from the start of the file. Two files, 14/17 and 14/20, have no
tracks; 14/17 is only 12 bytes long.

Track record, 16 bytes:

| Offset | Type | Meaning |
|---|---|---|
| 0x0 | u8 | property: 0x17 position, 0x4C rotation in degrees, 0x1B scale |
| 0x1 | u8 | axis: 0x45 x, 0x46 y, 0x47 z |
| 0x2 | u8 | interpolation: 0x23 Hermite, 0x49 linear |
| 0x3 | u8 | not read by the evaluator; 0 in most tracks, otherwise 0x54 or what looks like leftover data |
| 0x4 | u16 | start; bit 15 disables the track |
| 0x6 | u16 | length, normally the motion length |
| 0x8 | u16 | target |
| 0xA | u16 | index of the first key in the time pool |
| 0xC | u16 | index of the first key in the value pool |
| 0xE | u16 | key count |

The target is an ordinal, not an object index. 0x8000 + *k* is the *k*-th group
node (kind 0x3D) of the model in `OBJ1` order, counted from 0; 0x4000 + *k*
stands for point nodes (cameras) and a plain number for meshes. Every `MTNX`
track in the game targets a group.

### Evaluation

`0x8002DFF8` walks the tracks. A track has no effect before its first key and
holds its last value afterwards.

- Linear tracks (`0x8002E78C`) store one float per key.
- Hermite tracks (`0x8002E8E8`) store three floats per key: value, slope at this
  key, slope at the *next* key. With `u = (t - t0) / dt`:
  `v = (2u³-3u²+1)·p0 - (2u³-3u²)·p1 + (u³-2u²+u)·dt·m0 + (u³-u²)·dt·m1`,
  where `m0` and `m1` are both read from the earlier key.

`0x8002EAC0` is a second version that blends a motion into the current pose by a
weight and wraps angles to ±180° first.

## MTSK and SKNX

`MTSK`, u32 size, a complete `MTNX` block (it may have no tracks), then `SKNX`:

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | char[4] | `SKNX` |
| 0x04 | u32 | size, including these 8 bytes |
| 0x08 | u16 | length in frames |
| 0x0A | u16 | key count *n* |
| 0x0C | u16 | frames per key (always 2) |
| 0x0E | (u16, u16)[n+1] | per key: entry count, delta byte count |
| then | | per key: u16 entries, then packed deltas |

Entry bits:

| Bits | Meaning |
|---|---|
| 15-14 | position delta: 0 = 3×s16, 1 = 3×s8, 2 = 3×s4, 3 = none |
| 13-12 | normal delta: 1 = 3×s4, 2 = none, otherwise 3×s8 |
| 11-0 | vertex index in `VTX1` order |

Deltas form one stream of nibbles, high nibble first; a wide delta may start in
the middle of a byte. A key's stream is padded to a whole byte. Deltas are
relative to the previous key and are in scaled vertex units (after the `VTX1`
scale). Key 0 applies to the bind pose. The game keeps two decoded keys and
blends linearly between them (`0x80030414`, decoder `0x800308C0`).

`VTX1` lists a position once per normal or UV that uses it. The game merges
those duplicates and applies only the first delta of each. The files carry
matching deltas for the duplicates, which also identifies the model:

| Motion | Model |
|---|---|
| 19/340 | 19/339, a turning arrow |
| 19/348 to 19/352 | 19/347, a cannon |
| 46/14 | 46/13, a rocket |

The game's code agrees: the arrow and the rocket are each loaded together with
their motion, and the board results overlay uses 19/347 with those five motions.

## MTN1

An HMF chunk with the motion of one object:

| Offset | Type | Meaning |
|---|---|---|
| 0x0 | u16 | object index |
| 0x2 | u8 | entry count |
| 0x3 | u16 | length in frames |
| 0x5 | | entries: u16 size, then that many bytes, first byte = type |

| Type | US count | Content after the type byte |
|---|---|---|
| 0x0D | 9690 | u8 property, u16 start, u16 length, u8 axis, u8 interpolation, u8 0x54, u8 key count, keys |
| 0x4E | 21 | the same with a u8 bone number after the axis |
| 0x08 | 328 | material colour, see below |
| 0x56 | 91 | texture swap (`VX`, 13) or a no-op (`VW`, 78) |
| 0x0A | 3 | morph |

Keys are u16 frame plus f32 value, or plus three f32 for Hermite tracks. When
the object is a skeleton node, the loader falls back to the first bone.

- **0x08**: `52`, u16 0, u16 material index, `63 49` (`62 49` in two), u16 key
  count, then keys of RGBA8 plus u16 duration in frames.
  The loader is `0x8002DD4C`.
- **0x56 0x58**: u16 0, u16 `ATR1` index, u16 key count, then u16 `BMP1` id and
  u16 duration per key (`0x80033D0C`).
- **0x56 0x57**: u16 0, u16 0, `49`, u16 key count, then 6-byte keys. Every key
  value in the game is zero. Texture scrolling is a guess from the name.
- **0x0A**: u16 0, u16 count, then one shape per frame as a u16 `STRG` index that
  names a `DISP` chunk (`0x80011874`).

## DISP

| Offset | Type | Meaning |
|---|---|---|
| 0x0 | u16 | `STRG` index of the shape name |
| 0x2 | u16 | vertex count |
| 0x4 | u8 | 0x43 |
| 0x5 | u16 | 1 |
| 0x7 | f32 | scale |
| 0xB | | per vertex: u16 vertex index, s16 xyz, s8 normal xyz |

Positions replace the originals. The loader multiplies the scale by 5
(`0x800114C0`); without that factor shapes come out at a fifth of the model's size.

## MAP1

Walkable surface of a model, 28 in the US version.

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | u16, u16 | grid size *nx*, *nz* |
| 0x04 | u16 | 4 or 5, meaning unknown |
| 0x06 | u16 | total face count |
| 0x08 | f32, f32 | cell width and depth |
| 0x10 | | *nx*·*nz* cells of 12 bytes |
| then | | faces |

Cell: s16[3] links (-1 = none; how they are used is unknown), u16 0, u16 offset
of the first face in 16-bit units from the start of the face data, u16 face
count.

Face: u16 flags, then vertex indices. The top two bits give the shape: 2 is a
quad, 1 a triangle. The remaining flag bits (0x1200, 0x0200, 0x0300, 0x0400,
0x0500 and 0 occur) are probably surface attributes.

## What was checked

- Every motion in all four ROMs parses, and every `MTN1` and `SKNX` block is
  consumed to its last byte.
- All face counts in `MAP1` add up and all vertex indices are in range.
- Previews of idle, walk, run, jump and fall motions were rendered on the player
  characters and look right, as do the arrow, the rocket and the morphs.
- 19/352 folds the cannon's barrel into itself near the end of the preview. It is
  not known whether the game shows it like that.

## Pairing with models

Dirs 2-8 hold one playable character each: 160 motions, then the model at three
levels of detail (160-162). For other directories the extractor compares the
first keys of the position tracks with the joint offsets of candidate models.
That is a heuristic; `manifest.json` records the model and the error.
