"""N64 texel decoding to RGBA8888 numpy arrays."""
import numpy as np


def _nibbles(raw, w, h):
    stride = (w + 1) // 2
    a = np.frombuffer(raw[:stride * h], np.uint8).reshape(h, stride)
    return np.stack([a >> 4, a & 15], -1).reshape(h, stride * 2)[:, :w]


def rgba16(v):
    v = v.astype(np.uint32)
    c = [(v >> s & 31) for s in (11, 6, 1)]
    c = [(x << 3 | x >> 2) for x in c] + [(v & 1) * 255]
    return np.stack(c, -1).astype(np.uint8)


def indexed(raw, w, h, bpp, palette):
    """palette: (n, 4) uint8 array; short palettes are padded transparent."""
    idx = _nibbles(raw, w, h) if bpp == 4 else np.frombuffer(raw[:w * h], np.uint8).reshape(h, w)
    pal = np.zeros((256, 4), np.uint8)
    pal[:len(palette)] = palette
    return pal[idx]


def grey(i, a):
    return np.stack([i, i, i, a], -1).astype(np.uint8)


def intensity(raw, w, h, bpp):
    if bpp == 4:
        i = _nibbles(raw, w, h) * 17
    else:
        i = np.frombuffer(raw[:w * h], np.uint8).reshape(h, w)
    return grey(i, i)


def intensity_alpha(raw, w, h, bpp):
    if bpp == 16:
        a = np.frombuffer(raw[:w * h * 2], np.uint8).reshape(h, w, 2)
        return grey(a[..., 0], a[..., 1])
    if bpp == 8:
        a = np.frombuffer(raw[:w * h], np.uint8).reshape(h, w)
        return grey((a >> 4) * 17, (a & 15) * 17)
    n = _nibbles(raw, w, h)
    return grey((n >> 1) * 255 // 7, (n & 1) * 255)


def direct(raw, w, h, bpp):
    if bpp == 32:
        return np.frombuffer(raw[:w * h * 4], np.uint8).reshape(h, w, 4).copy()
    return rgba16(np.frombuffer(raw[:w * h * 2], ">u2").reshape(h, w))


def checkerboard(img, cell=8, a=200, b=235):
    """Composite RGBA over a checkerboard, for eyeballing transparency."""
    h, w = img.shape[:2]
    y, x = np.mgrid[:h, :w]
    bg = np.where((x // cell + y // cell) % 2, a, b)[..., None].astype(float)
    al = img[..., 3:4] / 255.0
    out = img[..., :3] * al + bg * (1 - al)
    return np.concatenate([out, np.full((h, w, 1), 255.0)], -1).astype(np.uint8)
