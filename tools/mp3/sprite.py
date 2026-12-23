"""Animated sprite container ("metasprites"). See docs/formats/sprite.md.

0x00 u32 frame table offset (always 0x20)
0x04 u32 animation table offset
0x08 u32 texel data offset
0x0C u32 palette offset
0x10 u16 frame count        0x12 u16 animation count
0x14 u16 cell width         0x16 u16 total height
0x18 u8  flags (0x80 = greyscale, no palette)
0x19 u8  bits per pixel     0x1A u8 palette colours (0 = 256)
"""
import struct
from dataclasses import dataclass, field

import numpy as np

from . import gfx


@dataclass
class Frame:
    offset: int
    width: int
    height: int
    cx: int                      # hotspot
    cy: int
    image: np.ndarray = None


@dataclass
class Step:
    frame: int                   # -1 = draw nothing
    duration: int                # in game ticks; 0xFFFF = hold/loop marker
    dx: int
    dy: int
    flags: int


@dataclass
class Sprite:
    bpp: int
    flags: int
    colours: int
    has_palette: bool
    frames: list = field(default_factory=list)
    animations: list = field(default_factory=list)


def is_sprite(b):
    if len(b) < 0x2C or b[:4] not in (b"\0\0\0\x20", b"\0\0\0\x1b"):
        return False
    ft, an, im, pl, nf = struct.unpack_from(">4IH", b)
    return an == ft + 12 * nf and an <= im <= pl <= len(b) and b[0x19] in (4, 8, 16, 32)


def parse(b):
    ft, an, im, pl, nf, na, _w, _h, fl, bpp, nc = struct.unpack_from(">4I4H3B", b)
    has_pal = pl < len(b) and bpp <= 8
    s = Sprite(bpp, fl, (nc or 256) if bpp <= 8 else 0, has_pal)
    pal = None
    if has_pal:
        n = min(nc or 256, (len(b) - pl) // 2)
        pal = gfx.rgba16(np.frombuffer(b[pl:pl + 2 * n], ">u2"))
    for i in range(nf):
        f = Frame(*struct.unpack_from(">I4H", b, ft + 12 * i))
        raw = b[f.offset:]
        if f.width and f.height:
            if bpp > 8:
                f.image = gfx.direct(raw, f.width, f.height, bpp)
            elif pal is not None:
                f.image = gfx.indexed(raw, f.width, f.height, bpp, pal)
            else:
                f.image = gfx.intensity(raw, f.width, f.height, bpp)
        s.frames.append(f)
    for i in range(na):
        p = an + struct.unpack_from(">I", b, an + 4 * i)[0] - an
        n = struct.unpack_from(">H", b, p)[0]
        s.animations.append([Step(*struct.unpack_from(">hHbbB", b, p + 2 + 7 * k))
                             for k in range(n)])
    return s


def canvas(sprite):
    """Bounding box that holds every frame aligned on its hotspot."""
    fr = [f for f in sprite.frames if f.image is not None]
    l = max(f.cx for f in fr)
    t = max(f.cy for f in fr)
    r = max(f.width - f.cx for f in fr)
    d = max(f.height - f.cy for f in fr)
    return l, t, max(l + r, 1), max(t + d, 1)


def compose(sprite, idx, dx=0, dy=0):
    l, t, w, h = canvas(sprite)
    out = np.zeros((h, w, 4), np.uint8)
    if 0 <= idx < len(sprite.frames) and sprite.frames[idx].image is not None:
        f = sprite.frames[idx]
        x, y = l - f.cx + dx, t - f.cy + dy
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + f.width, w), min(y + f.height, h)
        if x1 > x0 and y1 > y0:
            out[y0:y1, x0:x1] = f.image[y0 - y:y1 - y, x0 - x:x1 - x]
    return out


def sheet(sprite, max_width=1024):
    l, t, w, h = canvas(sprite)
    n = len(sprite.frames)
    cols = max(1, min(n, max_width // w, int(np.ceil(np.sqrt(n * h / w)))))
    rows = -(-n // cols)
    out = np.zeros((rows * h, cols * w, 4), np.uint8)
    for i in range(n):
        y, x = divmod(i, cols)
        out[y * h:y * h + h, x * w:x * w + w] = compose(sprite, i)
    return out
