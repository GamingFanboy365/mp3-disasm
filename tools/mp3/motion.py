"""Motion data: MTNX, MTSK/SKNX and the MTN1 / DISP / MAP1 chunks of HMF models.

Layout notes live in docs/formats/motion.md. The evaluators follow the game's
own routines (US addresses): 0x8002DFF8 applies a motion, 0x8002E78C and
0x8002E8E8 interpolate, 0x800308C0 decodes a skin key.
"""
import copy
import struct
from dataclasses import dataclass, field

import numpy as np

from . import hmf

PROPERTIES = {0x17: "position", 0x4C: "rotation", 0x1B: "scale", 0x4F: "position"}
AXES = {0x45: "x", 0x46: "y", 0x47: "z"}
LINEAR, HERMITE = 0x49, 0x23

T_OBJECT, T_BONE, T_COLOUR, T_TEXTURE, T_MORPH = 0x0D, 0x4E, 0x08, 0x56, 0x0A

GROUP_FLAG, POINT_FLAG = 0x8000, 0x4000


@dataclass
class Track:
    """One animated component. target is a group ordinal, bone or object index."""
    type: int
    prop: int
    axis: int
    interp: int
    start: int
    length: int
    target: int
    times: tuple = ()
    values: tuple = ()           # floats, or (value, slope, next slope) triples

    @property
    def disabled(self):
        return bool(self.start & 0x8000)


@dataclass
class Motion:
    frames: int = 0
    tracks: list = field(default_factory=list)
    embedded: bool = False       # True: targets are HMF object indices
    extras: list = field(default_factory=list)


@dataclass
class SkinMotion:
    frames: int
    step: int
    keys: list                   # per key: [(vertex, (dx, dy, dz) or None, normal delta or None)]


def is_motion(b):
    return b[:4] in (b"MTNX", b"MTSK")


def parse_mtnx(b):
    """Parse a whole MTNX block (tag included)."""
    if b[:4] != b"MTNX":
        raise ValueError("not MTNX")
    size = struct.unpack_from(">I", b, 4)[0]
    b = b[:8 + size]
    if len(b) < 24:              # 14/17 is an empty shell
        return Motion()
    n = b[9]
    frames, types, times, values = struct.unpack_from(">H3I", b, 10)
    m = Motion(frames)
    for i, o in enumerate(struct.unpack_from(">%dI" % n, b, 24)):
        prop, axis, interp, _, start, length, target, ti, vi, keys = struct.unpack_from(">4B6H", b, o)
        w = 3 if interp == HERMITE else 1
        v = struct.unpack_from(">%df" % (keys * w), b, values + 4 * vi)
        if w == 3:
            v = tuple(zip(v[0::3], v[1::3], v[2::3]))
        m.tracks.append(Track(b[types + i], prop, axis, interp, start, length, target,
                              struct.unpack_from(">%dH" % keys, b, times + 2 * ti), v))
    return m


def parse_mtn1(c, motion):
    """Add one MTN1 chunk payload to motion."""
    obj, n, frames = struct.unpack_from(">HBH", c)
    motion.frames = max(motion.frames, frames)
    p = 5
    for _ in range(n):
        size = struct.unpack_from(">H", c, p)[0]
        e = c[p + 2:p + 2 + size]
        p += 2 + size
        kind = e[0]
        if kind in (T_OBJECT, T_BONE):
            prop, start, length, axis = struct.unpack_from(">BHHB", e, 1)
            q, target = 7, obj
            if kind == T_BONE:
                target, q = e[7], 8
            interp, keys = e[q], e[q + 2]
            q += 3
            rec = struct.Struct(">Hfff" if interp == HERMITE else ">Hf")
            ks = [rec.unpack_from(e, q + rec.size * i) for i in range(keys)]
            motion.tracks.append(Track(
                kind, prop, axis, interp, start, length, target, tuple(k[0] for k in ks),
                tuple(k[1:] if interp == HERMITE else k[1] for k in ks)))
        elif kind == T_COLOUR:
            mat, _, keys = struct.unpack_from(">3H", e, 4)
            motion.extras.append(dict(
                type="material_colour", object=obj, material=mat,
                keys=[dict(rgba=list(e[10 + 6 * i:14 + 6 * i]),
                           frames=struct.unpack_from(">H", e, 14 + 6 * i)[0]) for i in range(keys)]))
        elif kind == T_TEXTURE and e[1] == 0x58:
            _, attr, keys = struct.unpack_from(">3H", e, 2)
            ks = [struct.unpack_from(">2H", e, 8 + 4 * i) for i in range(keys)]
            motion.extras.append(dict(type="texture_swap", object=obj, attribute=attr,
                                      keys=[dict(texture=a, frames=d) for a, d in ks]))
        elif kind == T_TEXTURE:
            keys = struct.unpack_from(">H", e, 7)[0]
            motion.extras.append(dict(
                type="unused_vw", object=obj,
                keys=[list(struct.unpack_from(">2hH", e, 9 + 6 * i)) for i in range(keys)]))
        elif kind == T_MORPH:
            _, keys = struct.unpack_from(">2H", e, 1)
            motion.extras.append(dict(type="morph", object=obj,
                                      shapes=list(struct.unpack_from(">%dH" % keys, e, 5))))
        else:
            raise ValueError("MTN1 entry type 0x%02X" % kind)
    if p != len(c):
        raise ValueError("MTN1 length mismatch")


def embedded(b):
    """The motion stored in an HMF model's MTN1 chunks, or None."""
    m = Motion(embedded=True)
    found = [parse_mtn1(c, m) for t, c in hmf.chunks(b) if t == "MTN1"]
    return m if found else None


def _nibbles(raw):
    a = np.frombuffer(raw, np.uint8)
    return np.stack([a >> 4, a & 15], -1).reshape(-1).astype(int).tolist()


def parse_sknx(b):
    """Parse a SKNX block. Its size field counts the 8-byte header too."""
    if b[:4] != b"SKNX":
        raise ValueError("not SKNX")
    size, frames, n, step = struct.unpack_from(">I3H", b, 4)
    # n + 1 keys: key 0 applies to the bind pose and is usually empty.
    table = [struct.unpack_from(">2H", b, 14 + 4 * i) for i in range(n + 1)]
    p = 14 + 4 * (n + 1)
    keys = []
    for count, length in table:
        heads = struct.unpack_from(">%dH" % count, b, p)
        nib = _nibbles(b[p + 2 * count:p + 2 * count + length])
        p += 2 * count + length
        at = 0

        def take(width):
            nonlocal at
            out = []
            for _ in range(3):
                v = 0
                for x in nib[at:at + width]:
                    v = v << 4 | x
                at += width
                out.append(v - (1 << 4 * width) if v >> (4 * width - 1) else v)
            return tuple(out)

        key = []
        for h in heads:
            pos = {3: 0, 2: 1, 1: 2, 0: 4}[h >> 14]
            nrm = {2: 0, 1: 1}.get(h >> 12 & 3, 2)
            key.append((h & 0xFFF, take(pos) if pos else None, take(nrm) if nrm else None))
        if len(nib) - at not in (0, 1):
            raise ValueError("SKNX key length mismatch")
        keys.append(key)
    if p != size:
        raise ValueError("SKNX size mismatch")
    return SkinMotion(frames, step, keys)


def parse_mtsk(b):
    """Return (Motion, SkinMotion) of an MTSK file."""
    if b[:4] != b"MTSK":
        raise ValueError("not MTSK")
    size = struct.unpack_from(">I", b, 12)[0]
    return parse_mtnx(b[8:16 + size]), parse_sknx(b[16 + size:])


def value(track, t):
    """Value at frame t, or None while the track is inactive."""
    k, v = track.times, track.values
    if not k or track.disabled or t < k[0]:
        return None
    first = (lambda x: x[0]) if track.interp == HERMITE else (lambda x: x)
    if t == 0 or len(k) == 1:
        return first(v[0])
    i = next((i for i, x in enumerate(k) if t < x), len(k))
    if i == len(k):
        return first(v[-1])
    dt, s = k[i] - k[i - 1], t - k[i - 1]
    if track.interp != HERMITE:
        return v[i - 1] + (v[i] - v[i - 1]) * s / dt
    p0, m0, m1 = v[i - 1]
    u = s / dt
    a = 2 * u ** 3 - 3 * u ** 2
    return ((a + 1) * p0 - a * v[i][0] + (u ** 3 - 2 * u ** 2 + u) * dt * m0
            + (u ** 3 - u ** 2) * dt * m1)


def colour(keys, t):
    """RGBA of a material colour track at frame t; each key says how long it takes to the next."""
    for a, b in zip(keys, keys[1:]):
        if t < a["frames"]:
            u = t / a["frames"]
            return [x + (y - x) * u for x, y in zip(a["rgba"], b["rgba"])]
        t -= a["frames"]
    return keys[-1]["rgba"]


def groups(model):
    """Group nodes in OBJ1 order; MTNX targets 0x8000 | n index this list."""
    return [n for n in model.nodes.values() if n.kind == hmf.NODE_GROUP]


def pose(model, motion, t, shapes=None):
    """Return a copy of model posed at frame t. shapes comes from displacements()."""
    out = copy.copy(model)
    out.nodes = {i: copy.copy(n) for i, n in model.nodes.items()}
    out.skeletons = {i: [(copy.copy(n), k) for n, k in s] for i, s in model.skeletons.items()}
    grp = groups(out)
    bones = [n for s in out.skeletons.values() for n, _ in s]
    for tr in motion.tracks:
        x = value(tr, t)
        if x is None or tr.prop not in PROPERTIES:
            continue
        node = None
        if tr.type == T_BONE:
            node = bones[tr.target] if tr.target < len(bones) else None
        elif motion.embedded:
            node = out.nodes.get(tr.target)
            if node is not None and node.kind == hmf.NODE_SKELETON:
                node = bones[0] if bones else None     # what the loader falls back to
        elif tr.target & GROUP_FLAG:
            i = tr.target & 0x3FFF
            node = grp[i] if i < len(grp) else None
        if node is None:
            continue
        name = {"position": "pos", "rotation": "rot", "scale": "scale"}[PROPERTIES[tr.prop]]
        v = list(getattr(node, name))
        v[tr.axis - 0x45] = x
        setattr(node, name, tuple(v))
    for e in motion.extras:
        if e["type"] == "material_colour" and e["keys"] and e["material"] < len(out.materials):
            # Give the material a diffuse colour of its own.
            mat = list(out.materials[e["material"]])
            mat[1] = len(out.colours)
            out.colours = np.vstack([out.colours, np.array([colour(e["keys"], t)], out.colours.dtype)])
            out.materials = list(out.materials)
            out.materials[e["material"]] = tuple(mat)
        if e["type"] == "morph" and e["shapes"] and shapes:
            s = shapes.get(e["shapes"][min(int(t), len(e["shapes"]) - 1)])
            if s is not None and len(s[0]):
                if out.vertices is model.vertices:
                    out.vertices, out.normals = model.vertices.copy(), model.normals.copy()
                out.vertices[s[0]], out.normals[s[0]] = s[1], s[2]
    return out


def skin(model, skn, t):
    """Return a copy of model with SKNX vertex deltas accumulated up to frame t."""
    out = copy.copy(model)
    n = len(model.vertices)
    acc = np.zeros((len(skn.keys), n, 3))
    nrm = np.zeros((len(skn.keys), n, 3))
    # Duplicate positions share one runtime vertex, so a delta moves them all.
    _, share = np.unique(model.vertices, axis=0, return_inverse=True)
    share = share.reshape(-1)
    cur, cun = np.zeros((share.max() + 1, 3)), np.zeros((share.max() + 1, 3))
    for i, key in enumerate(skn.keys):
        done = set()
        for v, dp, dn in key:
            if v >= n or share[v] in done:
                continue
            done.add(share[v])
            if dp:
                cur[share[v]] += dp
            if dn:
                cun[share[v]] += dn
        acc[i], nrm[i] = cur[share], cun[share]
    k = min(t / skn.step, len(skn.keys) - 1)
    i = int(k)
    j = min(i + 1, len(skn.keys) - 1)
    out.vertices = model.vertices + acc[i] + (acc[j] - acc[i]) * (k - i)
    out.normals = model.normals + (nrm[i] + (nrm[j] - nrm[i]) * (k - i)) / 127
    return out


def displacements(b):
    """DISP chunks: {name index: (vertex indices, positions, normals)}.

    These are replacement coordinates. The loader multiplies their scale by 5.
    """
    out = {}
    for t, c in hmf.chunks(b):
        if t == "DISP":
            i, n, _, _, scale = struct.unpack_from(">HHBHf", c)
            r = np.frombuffer(c[11:11 + 11 * n], np.dtype([("i", ">u2"), ("p", ">i2", 3), ("n", "i1", 3)]))
            out[i] = r["i"].astype(int), r["p"] * (scale * 5), r["n"] / 127
    return out


def collision(b):
    """MAP1 chunk as a dict, or None."""
    for t, c in hmf.chunks(b):
        if t != "MAP1":
            continue
        nx, nz, limit, total = struct.unpack_from(">4H", c)
        w, d = struct.unpack_from(">2f", c, 8)
        base = 16 + 12 * nx * nz
        cells = []
        for i in range(nx * nz):
            *link, zero, start, count = struct.unpack_from(">3h3H", c, 16 + 12 * i)
            p, faces = base + 2 * start, []
            for _ in range(count):
                f = struct.unpack_from(">H", c, p)[0]
                k = {2: 4, 1: 3}[f >> 14]
                faces.append((f, struct.unpack_from(">%dH" % k, c, p + 2)))
                p += 2 + 2 * k
            cells.append(dict(links=link, faces=faces))
        return dict(grid=(nx, nz), cell=(w, d), limit=limit, faces=total, cells=cells)
    return None
