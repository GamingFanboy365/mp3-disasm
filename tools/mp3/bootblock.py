"""The scrambled 64DD boot routine in the main segment.

One routine is stored scrambled and unscrambles itself before it runs. The key
is the byte sum of the block's own load address; byte 2 of every word has had
the key added and byte 3 has had it subtracted. We disassemble the plain code
and scramble it again after linking, so the key follows the link address.
See docs/main-segment.md.
"""
import struct

from .rom import ENTRY_ROM, MAIN_DELTA

SIZE = 0x344 + 0x50          # C part, then the cache-flush/jump trampoline


def find(data):
    """ROM offset of the block, located through its unscrambler."""
    for o in range(ENTRY_ROM, 0x90000, 4):
        if data[o:o + 2] == b"\x3C\x07" and data[o + 8:o + 16] == b"\x3C\x01\xFF\x00\x00\xE1\x70\x24":
            hi, lo = struct.unpack_from(">H2xH", data, o + 2)
            return (hi << 16) + lo - ((lo & 0x8000) << 1) - MAIN_DELTA
    raise ValueError("boot block not found")


def _shift(data, off, sign):
    vram = off + MAIN_DELTA
    key = sum(vram.to_bytes(4, "big")) & 0xFF
    out = bytearray(data)
    for o in range(off, off + SIZE, 4):
        out[o + 2] = (out[o + 2] + sign * key) & 0xFF
        out[o + 3] = (out[o + 3] - sign * key) & 0xFF
    return bytes(out)


def unscramble(data, off):
    return _shift(data, off, -1)


def scramble(data, off):
    return _shift(data, off, 1)
