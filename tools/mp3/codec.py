"""Decompressors for MainFS / string files.

Transcribed from the dispatcher at 0x8000B000 (US) and the five routines it
jumps to; see docs/compression.md.
"""
import struct

RAW, LZSS, SLIDE, FSLIDE, FSLIDE2, RLE = range(6)
NAMES = {0: "raw", 1: "lzss", 2: "slide", 3: "fslide", 4: "fslide2", 5: "rle"}


def _lzss(src, pos, size):
    out = bytearray()
    win = bytearray(1024)
    wp = 958
    flags = 0
    while len(out) < size:
        flags >>= 1
        if not flags & 0x100:
            flags = src[pos] | 0xFF00
            pos += 1
        if flags & 1:
            c = src[pos]
            pos += 1
            out.append(c)
            win[wp] = c
            wp = (wp + 1) & 1023
        else:
            b0, b1 = src[pos], src[pos + 1]
            pos += 2
            off = b0 | (b1 & 0xC0) << 2
            for i in range((b1 & 0x3F) + 3):
                c = win[(off + i) & 1023]
                out.append(c)
                win[wp] = c
                wp = (wp + 1) & 1023
    return bytes(out[:size]), pos


def _slide(src, pos, size):
    """Types 2, 3 and 4 share one bitstream; 3/4 merely skip the check that
    zero-fills references before the start of the output."""
    pos += 4                                   # repeated size, ignored
    out = bytearray()
    flags = nbits = 0
    while len(out) < size:
        if nbits == 0:
            flags = struct.unpack_from(">I", src, pos)[0]
            pos += 4
            nbits = 32
        if flags & 0x80000000:
            out.append(src[pos])
            pos += 1
        else:
            pair = src[pos] << 8 | src[pos + 1]
            pos += 2
            dist = (pair & 0xFFF) + 1
            n = pair >> 12
            if n:
                n += 2
            else:
                n = src[pos] + 18
                pos += 1
            for _ in range(n):
                p = len(out) - dist
                out.append(out[p] if p >= 0 else 0)
        flags = flags << 1 & 0xFFFFFFFF
        nbits -= 1
    return bytes(out[:size]), pos


def _rle(src, pos, size):
    out = bytearray()
    while len(out) < size:
        n = src[pos]
        pos += 1
        if n < 0x80:
            out += src[pos:pos + 1] * n
            pos += 1
        else:
            n -= 0x80
            out += src[pos:pos + n]
            pos += n
    return bytes(out[:size]), pos


def decompress(src, pos, size, ctype):
    """Return (data, end offset of the compressed stream)."""
    if ctype == RAW:
        return bytes(src[pos:pos + size]), pos + size
    if ctype == LZSS:
        return _lzss(src, pos, size)
    if ctype in (SLIDE, FSLIDE, FSLIDE2):
        return _slide(src, pos, size)
    if ctype == RLE:
        return _rle(src, pos, size)
    raise ValueError("unknown compression type %d" % ctype)
