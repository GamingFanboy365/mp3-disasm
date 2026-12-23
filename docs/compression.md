# Compression

MainFS and string files start with `u32 decompressed_size, u32 type`, followed
by the payload. The dispatcher is at `0x8000B000` (USA) and jumps through the
table at `0x800A6990`. Implementation: [`tools/mp3/codec.py`](../tools/mp3/codec.py).

| Type | Name here | Files (USA) | Routine (USA) |
|---|---|---|---|
| 0 | raw | 0 | `0x8000A230` |
| 1 | lzss | 4,444 | `0x8000A2CC` |
| 2 | slide | 128 | `0x8000A53C` |
| 3 | fslide | 0 | `0x8000A9E8` |
| 4 | fslide2 | 186 | `0x8000A9E8` |
| 5 | rle | 9 | `0x8000AE64` |

All routines read the ROM through one 1 KiB buffer that is refilled by DMA.

**lzss** - Okumura-style LZSS. The 1024-byte window starts zeroed with the write
position at 958. Flag bytes are read LSB first; 1 is a literal. A match is two
bytes, `oooooooo OOllllll`: absolute window offset `OOoooooooo`, length
`llllll + 3`.

**slide / fslide** - a repeated 4-byte size that the code skips, then 32-bit flag words
read MSB first; 1 is a literal. A match is two bytes, `LLLLdddd dddddddd`:
distance `d + 1`, length `L + 2`, or if `L` is 0 one more byte follows and the
length is that byte + 18. Type 2 writes zeros for references before the start
of the output. Types 3 and 4 share a routine without that check.

**rle** - a control byte `n`. Below 0x80 the next byte is repeated `n` times;
otherwise `n - 0x80` literal bytes follow.

## Checks

All 19,072 MainFS files in the four supported ROMs decompress to their stated
size, and each stream ends exactly where the next file begins, give or take one
byte of alignment.
