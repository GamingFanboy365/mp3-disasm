"""Small MainFS formats: loose textures, board layouts and fonts.

texture := u32 4, u32 bits (32), u32 width, u32 height, RGBA8888 texels
         | u32 5, u32 colours, u32 width, u32 height, RGBA5551 palette padded
           to 8 bytes, 8-bit indices
board   := u16 spaces, u16 chains, u16 8, u16 chain table offset,
           spaces x { u32 type, f32 x, y, z },
           chains x u16 offset (from the chain table), lists { u16 n, u16 space[n] }
font    := u32 palettes (12), u32 icons, u32 glyphs (offsets), RGBA5551 palettes,
           10x12 CI8 icons, then 10x12 4-bit glyphs from character 0x30
"""
import struct

import numpy as np

from . import gfx


def _texture(b):
    if len(b) < 16:
        return None
    kind, n, w, h = struct.unpack_from(">4I", b)
    if not (0 < w <= 1024 and 0 < h <= 1024):
        return None
    if kind == 4 and n == 32 and len(b) - 16 - w * h * 4 in range(8):
        return "rgba32", n, w, h, 16
    if kind == 5 and 0 < n <= 256:
        start = 16 + (n * 2 + 7 & ~7)
        if len(b) - start - w * h in range(8):
            return "ci8", n, w, h, start
    return None


def texture(b):
    """(format name, RGBA image) or None."""
    t = _texture(b)
    if not t:
        return None
    kind, n, w, h, start = t
    if kind == "rgba32":
        return kind, gfx.direct(b[start:], w, h, 32)
    return kind, gfx.indexed(b[start:], w, h, 8, gfx.rgba16(np.frombuffer(b, ">u2", n, 16)))


def board(b):
    """{"spaces": [...], "chains": [[space id]]} or None."""
    if len(b) < 8:
        return None
    n, c, first, table = struct.unpack_from(">4H", b)
    if first != 8 or not n or table != 8 + 16 * n or table + 2 * c > len(b):
        return None
    spaces, chains = [], []
    for i in range(n):
        flags, kind, x, y, z = struct.unpack_from(">HH3f", b, 8 + 16 * i)
        spaces.append(dict(type=kind, flags=flags, pos=[round(v, 3) for v in (x, y, z)]))
    for i in range(c):
        o = table + struct.unpack_from(">H", b, table + 2 * i)[0]
        if o + 2 > len(b):
            return None
        k = struct.unpack_from(">H", b, o)[0]
        if o + 2 + 2 * k > len(b):
            return None
        ids = list(struct.unpack_from(">%dH" % k, b, o + 2))
        if any(j >= n for j in ids):
            return None
        chains.append(ids)
    return dict(spaces=spaces, chains=chains)


def is_font(b):
    if len(b) < 12:
        return False
    pal, icons, glyphs = struct.unpack_from(">3I", b)
    return pal == 12 and pal < icons < glyphs < len(b) and (glyphs - icons) % 120 == 0


def font_sheet(b, columns=16):
    """Contact sheet of the 4-bit glyphs, 10x12 each, first cell = 0x30."""
    start = struct.unpack_from(">I", b, 8)[0]
    n = (len(b) - start) // 60
    g = np.zeros((-(-n // columns) * 12, columns * 10), np.uint8)
    for i in range(n):
        raw = np.frombuffer(b, np.uint8, 60, start + 60 * i)
        y, x = divmod(i, columns)
        g[y * 12:y * 12 + 12, x * 10:x * 10 + 10] = np.stack([raw >> 4, raw & 15], -1).reshape(12, 10)
    return n, g
