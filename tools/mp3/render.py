"""Tiny numpy software rasteriser for model previews (orthographic)."""
import numpy as np

from .hmf import WRAP_CLAMP, WRAP_MIRROR


def _wrap(t, size, mode):
    if mode == WRAP_CLAMP:
        t = np.clip(t, 0, 1)
    elif mode == WRAP_MIRROR:
        t = np.abs((t + 1) % 2 - 1)
    else:
        t = t % 1
    return np.minimum((t * size).astype(int), size - 1)


def render(tris, textures, size=256, yaw=25.0, pitch=15.0, ss=2):
    """Return an RGBA image, or None when there is nothing to draw."""
    if not tris:
        return None
    a, b = np.radians(yaw), np.radians(pitch)
    ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    rot = rx @ ry
    p = np.stack([t["p"] for t in tris]) @ rot.T
    if not np.isfinite(p).all():
        return None
    lo, hi = p.reshape(-1, 3).min(0), p.reshape(-1, 3).max(0)
    span = max(hi[0] - lo[0], hi[1] - lo[1])
    if span <= 0:
        return None
    n = size * ss
    k = n * 0.94 / span
    mid = (lo + hi) / 2
    sx = (p[..., 0] - mid[0]) * k + n / 2
    sy = n / 2 - (p[..., 1] - mid[1]) * k
    sz = p[..., 2]
    img = np.zeros((n, n, 3))
    alpha = np.zeros((n, n))
    zbuf = np.full((n, n), -np.inf)
    light = np.array([0.35, 0.6, 0.72])
    light /= np.linalg.norm(light)
    # Translucent texels are drawn back to front after the opaque ones.
    soft = {i for i, t in textures.items()
            if ((t[..., 3] > 8) & (t[..., 3] < 247)).mean() > 0.05}
    order = sorted(range(len(tris)), key=lambda i: (tris[i]["tex"] in soft, sz[i].mean()))
    for i in order:
        t = tris[i]
        x, y = sx[i], sy[i]
        x0, x1 = max(int(x.min()), 0), min(int(np.ceil(x.max())) + 1, n)
        y0, y1 = max(int(y.min()), 0), min(int(np.ceil(y.max())) + 1, n)
        if x1 <= x0 or y1 <= y0:
            continue
        area = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if abs(area) < 1e-9:
            continue
        gy, gx = np.mgrid[y0:y1, x0:x1] + 0.5
        w0 = ((x[1] - gx) * (y[2] - gy) - (x[2] - gx) * (y[1] - gy)) / area
        w1 = ((x[2] - gx) * (y[0] - gy) - (x[0] - gx) * (y[2] - gy)) / area
        w2 = 1 - w0 - w1
        z = w0 * sz[i][0] + w1 * sz[i][1] + w2 * sz[i][2]
        hit = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (z >= zbuf[y0:y1, x0:x1] - 1e-6)
        if not hit.any():
            continue
        w = np.stack([w0[hit], w1[hit], w2[hit]], -1)
        c = w @ t["col"]
        a_ = c[:, 3] / 255
        c = c[:, :3]
        if t["tex"] is not None:
            tx = textures[t["tex"]]
            uv = w @ t["uv"]
            s = _wrap(uv[:, 0], tx.shape[1], t["wrap"][0])
            v = _wrap(uv[:, 1], tx.shape[0], t["wrap"][1])
            q = tx[v, s]
            c = c * q[:, :3] / 255
            a_ = a_ * q[:, 3] / 255
        nr = (w @ t["n"]) @ rot.T
        if np.abs(nr).sum() > 0:
            c = c * (0.55 + 0.45 * np.abs(nr @ light))[:, None]
        keep = a_ > 0.03
        yy, xx = np.nonzero(hit)
        yy, xx, c, a_, zz = yy[keep] + y0, xx[keep] + x0, c[keep], a_[keep], z[hit][keep]
        img[yy, xx] = c * a_[:, None] + img[yy, xx] * (1 - a_[:, None])
        alpha[yy, xx] = a_ + alpha[yy, xx] * (1 - a_)
        solid = a_ > 0.5
        zbuf[yy[solid], xx[solid]] = zz[solid]
    if not alpha.any():
        return None
    img = img.reshape(size, ss, size, ss, 3).mean((1, 3))
    alpha = alpha.reshape(size, ss, size, ss).mean((1, 3))
    rgb = np.where(alpha[..., None] > 0, img / np.maximum(alpha[..., None], 1e-6), 0)
    return np.concatenate([np.clip(rgb, 0, 255), alpha[..., None] * 255], -1).astype(np.uint8)
