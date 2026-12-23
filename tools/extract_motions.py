#!/usr/bin/env python3
"""Extract motion data as JSON, optionally with animated previews.

Writes, under <out>/<dir>/:

  <file>.json          tracks and keyframes (MTNX, MTSK, and MTN1 inside HMF models)
  <file>.gif           with --previews: the motion played on its model
  <file>_strip.png     with --previews: --frames evenly spaced poses side by side

A motion file does not name its model. For previews the model is looked up in
the same directory, then among the playable characters: the one whose joint
offsets agree best with the position tracks of the motion. The match and its
median error in model units are recorded in manifest.json.
"""
import json
from functools import lru_cache

import numpy as np
from PIL import Image

from mp3 import cli, gfx, hmf, motion, render


CHARACTER_DIRS = range(2, 10)


def _round(v):
    return [_round(x) for x in v] if isinstance(v, (tuple, list)) else float("%.7g" % v)


def track_json(t):
    kind = {0x8000: "group", 0x4000: "point"}.get(t.target & 0xC000, "mesh")
    return dict(property=motion.PROPERTIES.get(t.prop, "0x%02X" % t.prop),
                axis=motion.AXES.get(t.axis, "0x%02X" % t.axis),
                interpolation="hermite" if t.interp == motion.HERMITE else "linear",
                target=t.target & 0x3FFF, kind=kind, start=t.start, length=t.length,
                keys=[[f, *(_round(v) if isinstance(v, tuple) else [_round(v)])]
                      for f, v in zip(t.times, t.values)])


def motion_json(m):
    out = dict(frames=m.frames, tracks=[track_json(t) for t in m.tracks])
    if m.embedded:
        for t, j in zip(m.tracks, out["tracks"]):
            j["target"] = t.target
            j["kind"] = "bone" if t.type == motion.T_BONE else "object"
        out["extras"] = m.extras
    return out


def write(path, obj):
    path.write_text(json.dumps(obj, separators=(",", ":")) + "\n")


@lru_cache(maxsize=None)
def models(d):
    """[(file, model, joint positions)] of one directory, loaded once per worker."""
    out = []
    for f, e in enumerate(cli._fs[d]):
        b = e.read()
        if hmf.is_hmf(b):
            m = hmf.parse(b)
            out.append((f, m, np.array([n.pos for n in motion.groups(m)]).reshape(-1, 3)))
    return out


def pair(d, m):
    """Best (directory, file, model, median joint offset error) for a motion.

    Joint offsets hardly move during a motion, so the first key of every
    non-root position track is compared with the model's bind pose. Models of
    the same directory win over the playable characters in dirs 2-9.
    """
    want = [(t.target & 0x3FFF, t.axis - 0x45,
             t.values[0][0] if t.interp == motion.HERMITE else t.values[0]) for t in m.tracks
            if t.prop == 0x17 and t.target & 0x8000 and t.target & 0x3FFF and t.values]
    need = 1 + max((t.target & 0x3FFF for t in m.tracks if t.target & 0x8000), default=-1)

    step = 5 if d in CHARACTER_DIRS else 1       # coarse: one character, several polygon counts

    def best(dirs):
        found = []
        for e in dirs:
            for f, model, pos in models(e):
                if len(pos) >= max(need, 1):
                    err = float(np.median([abs(pos[i][a] - v) for i, a, v in want])) if want else 0.0
                    found.append((round(err / step), len(pos) - need, -len(model.faces), e, f, model, err))
        return min(found, key=lambda x: x[:5], default=None)

    r = best([d])
    if d not in CHARACTER_DIRS and need > 1 and (r is None or r[6] > 1):
        r = min(filter(None, (r, best([e for e in CHARACTER_DIRS if e != d]))),
                key=lambda x: x[0], default=None)
    return r and (r[3], r[4], r[5], round(r[6], 3))


def framing(sets, yaw, pitch):
    """Invisible triangles spanning every frame, so that render() keeps one scale."""
    a, b = np.radians(yaw), np.radians(pitch)
    right = np.array([np.cos(a), 0, np.sin(a)])
    up = np.array([np.sin(b) * np.sin(a), np.cos(b), -np.sin(b) * np.cos(a)])
    p = np.concatenate([np.stack([t["p"] for t in s]).reshape(-1, 3) for s in sets if s])
    ends = [p[i] for v in (right, up) for i in ((p @ v).argmin(), (p @ v).argmax())]
    z = np.zeros((3, 3))
    return [dict(p=np.stack([e] * 3), n=z, uv=z[:, :2], col=np.zeros((3, 4)), tex=None, wrap=(0, 0))
            for e in ends]


def animate(poser, frames, textures, path, opts):
    n = max(2, min(opts["frames"], max(frames, 2)))
    times = np.linspace(0, max(frames - 1, 1), n)
    sets = [hmf.triangles(poser(t)) for t in times]
    if not any(sets):
        return False
    extra = framing(sets, opts["yaw"], opts["pitch"])
    imgs = []
    for s in sets:
        im = render.render(s + extra, textures, opts["size"], opts["yaw"], opts["pitch"])
        imgs.append(im if im is not None else np.zeros((opts["size"], opts["size"], 4), np.uint8))
    Image.fromarray(np.concatenate(imgs, 1)).save(path.parent / (path.name + "_strip.png"))
    flat = [Image.fromarray(np.ascontiguousarray(gfx.checkerboard(i)[..., :3])) for i in imgs]
    flat[0].save(path.parent / (path.name + ".gif"), save_all=True, append_images=flat[1:],
                 duration=max(20, round(1000 * max(frames, 1) / 30 / n)), loop=0)
    return True


def one(b, d, f, out, opts):
    model = skn = None
    info = {}
    if b[:4] == b"MTNX":
        m = motion.parse_mtnx(b)
        info["kind"] = "MTNX"
    elif b[:4] == b"MTSK":
        m, skn = motion.parse_mtsk(b)
        info["kind"] = "MTSK"
    elif hmf.is_hmf(b):
        m = motion.embedded(b)
        if m is None:
            return None
        info["kind"] = "MTN1"
    else:
        return None
    p = out / ("%03d" % d)
    p.mkdir(exist_ok=True)
    data = motion_json(m)
    info.update(frames=m.frames, tracks=len(m.tracks), extras=len(m.extras))
    if skn:
        data["skin"] = dict(step=skn.step, keys=[[[v, a, n] for v, a, n in k] for k in skn.keys])
        info["skin_keys"] = len(skn.keys)
    write(p / ("%03d.json" % f), data)
    if not opts["previews"] or not (m.tracks or m.extras or skn):
        return info

    if m.embedded:
        model, shapes = hmf.parse(b), motion.displacements(b)
        poser = lambda t: motion.pose(model, m, t, shapes)
    elif skn:
        need = 1 + max((v for k in skn.keys for v, _, _ in k), default=0)
        found = [(f - g, g, x) for g, x, _ in models(d) if g < f and len(x.vertices) >= need]
        if not found:
            return info
        _, g, model = min(found, key=lambda x: x[0])
        info["model"] = "%03d/%03d" % (d, g)
        poser = lambda t: motion.skin(motion.pose(model, m, t), skn, t)
    else:
        best = pair(d, m)
        if not best:
            return info
        md, mf, model, info["offset_error"] = best
        info["model"] = "%03d/%03d" % (md, mf)
        poser = lambda t: motion.pose(model, m, t)
    info["preview"] = animate(poser, m.frames, model.textures, p / ("%03d" % f), opts)
    return info


if __name__ == "__main__":
    ap = cli.parser(__doc__, "motions")
    ap.add_argument("--previews", action="store_true", help="also render GIFs and PNG strips (slow)")
    ap.add_argument("--frames", type=int, default=12, help="poses per preview")
    ap.add_argument("--size", type=int, default=128, help="preview size in pixels")
    ap.add_argument("--yaw", type=float, default=25)
    ap.add_argument("--pitch", type=float, default=15)
    args = ap.parse_args()
    rom, out, res = cli.run(one, args, "motions", dict(previews=args.previews, frames=args.frames,
                                                       size=args.size, yaw=args.yaw, pitch=args.pitch))
    cli.write_json(out / "manifest.json", {"%03d/%03d" % k: v for k, v in res.items()})
    kinds = [r["kind"] for r in res.values()]
    print("%s: %d MTNX, %d MTSK, %d models with MTN1, %d tracks, %d previews -> %s" % (
        rom.version, kinds.count("MTNX"), kinds.count("MTSK"), kinds.count("MTN1"),
        sum(r["tracks"] for r in res.values()), sum(r.get("preview", False) for r in res.values()), out))
