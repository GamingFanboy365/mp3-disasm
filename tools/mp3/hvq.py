"""HVQ-MPS 1.1 still-image decoder (backgrounds and minigame screenshots).

Transcribed from the US main segment: codebook setup at 0x80069E68, plane
parsing at 0x800698E8, 4x4 block reconstruction at 0x80066A44 and colour
conversion at 0x800677B8 / 0x80067D50. See docs/formats/hvq.md.
"""
import struct

import numpy as np

MAGIC = b"HVQ-MPS 1.1"
NEST_LONG, NEST_SHORT = 70, 38
_DIV = [0] + [0x1000 // i for i in range(1, 512)]


def is_codebook(b):
    return b[:11] == MAGIC


class _Bits:
    """MSB-first reader over 32-bit big-endian words, as the game does it."""

    def __init__(self, b, off):
        size = struct.unpack_from(">I", b, off)[0]
        self.b, self.p, self.empty = b, off + 4, size == 0
        self.word = self.left = 0

    def bit(self):
        if not self.left:
            self.word = struct.unpack_from(">I", self.b.ljust(self.p + 4, b"\0"), self.p)[0]
            self.p += 4
            self.left = 32
        self.left -= 1
        return self.word >> self.left & 1

    def byte(self):
        v = 0
        for _ in range(8):
            v = v << 1 | self.bit()
        return v


def _tree(bits, leaf):
    """1 = internal node (0-branch first), 0 = leaf followed by 8 bits."""
    if bits.empty:
        return leaf(0)
    if bits.bit():
        zero = _tree(bits, leaf)
        return (zero, _tree(bits, leaf))
    return leaf(bits.byte())


def _symbol(bits, tree):
    while type(tree) is tuple:
        tree = tree[bits.bit()]
    return tree


def _s8(v):
    return v - 256 if v & 0x80 else v


class Codebook:
    """One "HVQ-MPS 1.1" file: Huffman trees plus the 70x38 basis "nest"."""

    def __init__(self, b):
        if not is_codebook(b):
            raise ValueError("not an HVQ-MPS 1.1 file")
        (self.size, self.width, self.height, self.hs, self.vs, shifts,
         self.portrait) = struct.unpack_from(">I2H4B", b, 0x10)
        trees = struct.unpack_from(">4I", b, 0x1C)
        dcs = shifts >> 4
        self.shift = 12 - (shifts & 15)
        self.dc_lo, self.dc_hi = -0x80 << dcs, 0x7F << dcs
        self.t_basis = _tree(_Bits(b, trees[0]), lambda v: v)
        self.t_dc = _tree(_Bits(b, trees[1]), lambda v: _s8(v) << dcs)
        self.t_scale = _tree(_Bits(b, trees[2]), lambda v: _s8(v) << 2)
        bits = _Bits(b, trees[3])
        tree = _tree(bits, lambda v: _s8(v) << 4)
        nest = bytearray(NEST_LONG * NEST_SHORT)
        acc = 0
        for i in range(len(nest)):
            acc = (acc + _symbol(bits, tree)) & 0xFF
            nest[i] = acc
        self.nest = np.frombuffer(bytes(nest), np.uint8).astype(np.int64)
        self.stride = NEST_SHORT if self.portrait else NEST_LONG


def _dc_delta(bits, cb):
    total = 0
    while True:
        v = _symbol(bits, cb.t_dc)
        total += v
        if v != cb.dc_lo and v != cb.dc_hi:
            return total


def _dc_plane(bits, cb, w, h):
    rows = []
    acc = 0
    row = []
    for _ in range(w):
        acc = (acc + _dc_delta(bits, cb)) & 0xFF
        row.append(acc)
    rows.append(row)
    for _ in range(h - 1):
        prev, row = rows[-1], []
        pred = prev[0]
        for x in range(w):
            v = (pred + _dc_delta(bits, cb)) & 0xFF
            row.append(v)
            pred = ((prev[x + 1] if x + 1 < w else 0) + v) >> 1
        rows.append(row)
    return rows


# 4x4 interpolation from the DC of a block and its four neighbours (0x80066A8C).
def _smooth(c, t, b, l, r):
    v = 8 * c + 4
    tb, lr = t - b, l - r
    s, d = tb + lr, tb - lr
    tl, tr, bl, br = (t + l - 2 * c, t + r - 2 * c, b + l - 2 * c, b + r - 2 * c)
    p, q, m, n = v + s, v + d, v - d, v - s
    return [x >> 3 for x in (
        p + tl, p + t - l, q + t - r, q + tr,
        p - t + l, v - br, v - bl, q - t + r,
        m - b + l, v - tr, v - tl, n - b + r,
        m + bl, m + b - l, n + b - r, n + br)]


def _basis_block(cb, raw, pos, scale_bits, count, dc):
    out = np.full(16, (dc << cb.shift) + (1 << (cb.shift - 1)), np.int64)
    acc = 0
    for _ in range(count):
        w = raw[pos] << 8 | raw[pos + 1]
        pos += 2
        a, b = w & 0x3F, w >> 6 & 0x1F
        s11, s12 = w >> 11 & 1, w >> 12 & 1
        if cb.portrait:
            base, xs, ys = b + a * cb.stride, s12 + 1, (s11 + 1) * cb.stride
        else:
            base, xs, ys = a + b * cb.stride, s11 + 1, (s12 + 1) * cb.stride
        e = cb.nest[(base + np.arange(4)[:, None] * ys + np.arange(4) * xs).ravel()]
        e = e - (int(e.sum()) >> 4)
        acc += _symbol(scale_bits, cb.t_scale)
        k = _DIV[int(np.abs(e).max())] * (acc + (w >> 13 & 3))
        out += e * (-k if w & 0x8000 else k)
    return out >> cb.shift, pos


def _plane(cb, basis, dcs, bw, bh, raw, pos, scale_bits, hs, vs):
    """Reconstruct a plane of 4x4 blocks; blocks are visited MCU by MCU."""
    out = np.zeros((bh, bw, 16), np.int64)
    for my in range(0, bh, vs):
        for mx in range(0, bw, hs):
            for y in range(my, my + vs):
                for x in range(mx, mx + hs):
                    n, c = basis[y * bw + x], dcs[y][x]
                    if n == 0:
                        def near(yy, xx):
                            if 0 <= yy < bh and 0 <= xx < bw and basis[yy * bw + xx] == 0:
                                return dcs[yy][xx]
                            return c
                        out[y, x] = _smooth(c, near(y - 1, x), near(y + 1, x),
                                            near(y, x - 1), near(y, x + 1))
                    elif n == 8:
                        out[y, x] = np.frombuffer(raw, np.uint8, 16, pos)
                        pos += 16
                    else:
                        out[y, x], pos = _basis_block(cb, raw, pos, scale_bits, n, c)
    return out.reshape(bh, bw, 4, 4).transpose(0, 2, 1, 3).reshape(bh * 4, bw * 4)


def decode(cb, b, off=0):
    """Decode one picture. `b[off:]` is a frame body (offset table first), with
    or without the leading "HVQS" tag. Returns RGBA at the game's 5-bit depth."""
    if b[off:off + 4] == b"HVQS":
        off += 4
    b = b[off:]
    h = struct.unpack_from(">12I", b)
    # h[0] is the body size; h[3:6] DC, h[6:9] scale, h[9:12] raw data per plane
    bw, bh = cb.width // 4, cb.height // 4
    cw, ch = bw // cb.hs, bh // cb.vs
    yb, cbits = _Bits(b, h[1]), _Bits(b, h[2])
    basis_y = [_symbol(yb, cb.t_basis) for _ in range(bw * bh)]
    both = [_symbol(cbits, cb.t_basis) for _ in range(cw * ch)]
    basis = (basis_y, [v & 15 for v in both], [v >> 4 for v in both])
    planes = []
    for i, bn in enumerate(basis):
        w, ht, hs, vs = (bw, bh, cb.hs, cb.vs) if i == 0 else (cw, ch, 1, 1)
        dc = _dc_plane(_Bits(b, h[3 + i]), cb, w, ht)
        planes.append(_plane(cb, bn, dc, w, ht, b, h[9 + i] + 4, _Bits(b, h[6 + i]), hs, vs))
    y, u, v = planes
    u = u.repeat(cb.vs, 0).repeat(cb.hs, 1) - 128
    v = v.repeat(cb.vs, 0).repeat(cb.hs, 1) - 128
    rgb = np.stack([y * 64 + 90 * v, y * 64 - 46 * v - 22 * u, y * 64 + 113 * u], -1)
    rgb = np.clip((rgb + 32) >> 6, 0, 255) >> 3
    rgb = (rgb << 3 | rgb >> 2).astype(np.uint8)
    return np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)])


# --- containers -----------------------------------------------------------

def background_directories(rom):
    """[[(start, end), ...], ...]: entries of every background in the HVQ FS."""
    d, base = rom.data, rom.info["hvq"]

    def offsets(o):
        n = struct.unpack_from(">I", d, o)[0]
        return [o + x for x in struct.unpack_from(">%dI" % n, d, o + 4)]

    out = []
    for o in offsets(base)[:-1]:               # last entry = end marker
        t = offsets(o)
        out.append(list(zip(t, t[1:])))
    return out


def parse_info(b):
    """0x3C-byte header entry: tile size, grid and 11 camera floats."""
    tw, th, cols, rows = struct.unpack_from(">4I", b)
    return dict(tile_width=tw, tile_height=th, columns=cols, rows=rows,
                camera=[round(x, 4) for x in struct.unpack_from(">11f", b, 16)])
