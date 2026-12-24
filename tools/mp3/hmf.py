"""HMF ("Hudson model format") parser: IFF container, form type HBIN.

Layout notes live in docs/formats/hmf.md.
"""
import struct
from dataclasses import dataclass, field

import numpy as np

from . import gfx

NODE_MESH, NODE_GROUP, NODE_SKELETON, NODE_POINT = 0x3A, 0x3D, 0x10, 0x61
FACE_TRI, FACE_LINE, FACE_QUAD = 0x16, 0x30, 0x35
WRAP_MIRROR, WRAP_REPEAT, WRAP_CLAMP = 0x2C, 0x2D, 0x2E


def is_hmf(b):
    return b[:4] == b"FORM" and b[8:12] == b"HBIN"


def chunks(b):
    p = 12
    out = []
    while p + 8 <= len(b):
        tag = b[p:p + 4].decode("latin1")
        n = struct.unpack_from(">I", b, p + 4)[0]
        out.append((tag, b[p + 8:p + 8 + n]))
        p += 8 + n + (n & 1)
    return out


@dataclass
class Node:
    kind: int
    index: int
    children: list = field(default_factory=list)
    face_start: int = 0
    face_count: int = 0
    pos: tuple = (0, 0, 0)
    rot: tuple = (0, 0, 0)       # degrees
    scale: tuple = (1, 1, 1)


@dataclass
class Face:
    kind: int
    verts: tuple                 # vertex indices
    colours: tuple               # COL1 index per corner, or -1
    uvs: tuple                   # ((u, v), ...) or ()
    material: int
    attribute: int               # ATR1 index, or -1
    flags: int                   # 0x36 lit, 0x37 vertex coloured


@dataclass
class Model:
    nodes: dict = field(default_factory=dict)
    root: int = 0
    vertices: np.ndarray = None
    normals: np.ndarray = None
    faces: list = field(default_factory=list)
    colours: np.ndarray = None
    materials: list = field(default_factory=list)
    attributes: list = field(default_factory=list)
    textures: dict = field(default_factory=dict)
    strings: list = field(default_factory=list)
    skeletons: dict = field(default_factory=dict)
    tags: list = field(default_factory=list)


def _nodes(b, m):
    n, _ = struct.unpack_from(">2H", b)
    p = 4
    for k in range(n):
        size, kind, idx = struct.unpack_from(">HBH", b, p)
        q = p + 5
        node = Node(kind, idx)
        trs = None
        if kind == NODE_GROUP:
            c = struct.unpack_from(">H", b, q)[0]
            node.children = list(struct.unpack_from(">%dH" % c, b, q + 2))
            trs = q + 2 + 2 * c
        elif kind == NODE_SKELETON:
            node.children = [struct.unpack_from(">H", b, q)[0]]
            trs = q + 2
        elif kind == NODE_MESH:
            node.face_start, node.face_count = struct.unpack_from(">2H", b, q + 1)
            trs = q + 5
        elif kind == NODE_POINT:
            trs = q
        if trs is not None:
            f = struct.unpack_from(">9f", b, trs)
            node.pos, node.rot, node.scale = f[0:3], f[3:6], f[6:9]
        m.nodes.setdefault(idx, node)
        if k == 0:
            m.root = idx
        p += 2 + size


def _skeleton(b, m):
    """Bones are stored in pre-order; each records how many children follow."""
    idx, n = struct.unpack_from(">HB", b)
    bones = []
    for i in range(n):
        p = 3 + 56 * i
        obj = struct.unpack_from(">H", b, p + 1)[0]
        f = struct.unpack_from(">9f", b, p + 3)
        kids = struct.unpack_from(">H", b, p + 53)[0]
        bones.append((Node(0x01, obj, pos=f[0:3], rot=f[3:6], scale=f[6:9]), kids))
    m.skeletons[idx] = bones


def _faces(b, m):
    n = struct.unpack_from(">H", b)[0]
    p = 8
    for _ in range(n):
        kind = b[p]
        p += 1
        k = {FACE_TRI: 3, FACE_QUAD: 4, FACE_LINE: 2}[kind]
        if kind == FACE_LINE:
            c = [struct.unpack_from(">2h", b, p + 4 * i) for i in range(k)]
            mat, flags = struct.unpack_from(">hB", b, p + 4 * k)
            m.faces.append(Face(kind, tuple(x[0] & 0xFFFF for x in c),
                                tuple(x[1] for x in c), (), mat, -1, flags))
            p += 4 * k + 3
            continue
        c = [struct.unpack_from(">Hhff", b, p + 12 * i) for i in range(k)]
        p += 12 * k
        mat, atr, flags = struct.unpack_from(">2hB", b, p)
        p += 5
        m.faces.append(Face(kind, tuple(x[0] for x in c), tuple(x[1] for x in c),
                            tuple(x[2:4] for x in c), mat, atr, flags))


def _texture(b, palettes):
    idx, fmt, bits, w, h = struct.unpack_from(">HHBHH", b)
    if fmt in (0x128, 0x228):
        pal = struct.unpack_from(">H", b, 9)[0]
        raw = b[17:]
        bpp = 4 if len(raw) < w * h else 8
        if fmt == 0x228:
            bpp = 4 if bits <= 16 else 8
        return idx, gfx.indexed(raw, w, h, bpp, palettes.get(pal, np.zeros((0, 4), np.uint8)))
    raw = b[13:]
    fn = {0x124: gfx.intensity, 0x125: gfx.intensity_alpha, 0x127: gfx.direct}[fmt]
    return idx, fn(raw, w, h, bits)


def parse(b):
    m = Model()
    ch = chunks(b)
    m.tags = [t for t, _ in ch]
    palettes = {}
    for t, c in ch:
        if t == "PAL1":
            i, n = struct.unpack_from(">2H", c)
            palettes[i] = np.frombuffer(c[4:4 + 4 * n], np.uint8).reshape(-1, 4)
    for t, c in ch:
        if t == "OBJ1":
            _nodes(c, m)
        elif t == "COL1":
            m.colours = np.frombuffer(c[2:], np.uint8).reshape(-1, 4)
        elif t == "MAT1":
            n = struct.unpack_from(">H", c)[0]
            m.materials = [struct.unpack_from(">3HfH", c, 2 + 12 * i) for i in range(n)]
        elif t == "ATR1":
            n = struct.unpack_from(">H", c)[0]
            for i in range(n):
                e = c[2 + 13 * i:15 + 13 * i]
                m.attributes.append(dict(wrap_s=e[5], wrap_t=e[6],
                                         texture=struct.unpack_from(">H", e, 10)[0]))
        elif t == "VTX1":
            n, _, scale = struct.unpack_from(">2Hf", c)
            v = np.frombuffer(c[8:8 + 9 * n], np.dtype([("p", ">i2", 3), ("n", "i1", 3)]))
            m.vertices = v["p"].astype(np.float64) * scale
            m.normals = v["n"].astype(np.float64) / 127
        elif t == "FAC1":
            _faces(c, m)
        elif t == "SKL1":
            _skeleton(c, m)
        elif t == "BMP1":
            i, img = _texture(c, palettes)
            m.textures[i] = img
        elif t == "STRG":
            n = struct.unpack_from(">H", c)[0]
            p = 2 + n
            for ln in c[2:2 + n]:
                m.strings.append(c[p:p + ln].decode("ascii", "replace"))
                p += ln
    return m


def matrix(node):
    """T * Rz * Ry * Rx * S"""
    rx, ry, rz = np.radians(node.rot)
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    r = (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
         @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
         @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))
    out = np.eye(4)
    out[:3, :3] = r * np.asarray(node.scale)
    out[:3, 3] = node.pos
    return out


def instances(m):
    """Yield (mesh node, world matrix) in scene order."""
    seen = set()

    def walk(i, mat, path):
        node = m.nodes.get(i)
        if node is None or i in path:
            return
        mat = mat @ matrix(node)
        seen.add(i)
        if node.kind == NODE_MESH:
            yield node, mat
        if node.kind == NODE_SKELETON:
            for c in node.children:
                bones = iter(m.skeletons.get(c, ()))
                for top in bones:           # a skeleton may have several roots
                    yield from bone(top, bones, mat, path | {i})
            return
        for c in node.children:
            yield from walk(c, mat, path | {i})

    def bone(entry, rest, mat, path):
        if entry is None:
            return
        node, kids = entry
        mat = mat @ matrix(node)
        yield from walk(node.index, mat, path)
        for _ in range(kids):
            yield from bone(next(rest, None), rest, mat, path)

    yield from walk(m.root, np.eye(4), frozenset())


def lines(m):
    """Line faces as a list of dicts in world space. Only four models have any."""
    out = []
    for node, mat in instances(m):
        for f in m.faces[node.face_start:node.face_start + node.face_count]:
            if f.kind != FACE_LINE or max(f.verts) >= len(m.vertices):
                continue
            col = np.full((2, 4), 255.0)
            if any(c >= 0 for c in f.colours):
                for k, c in enumerate(f.colours):
                    if 0 <= c < len(m.colours):
                        col[k] = m.colours[c]
            elif 0 <= f.material < len(m.materials):
                col[:] = m.colours[m.materials[f.material][1]]
            elif len(m.colours) == 1:
                col[:] = m.colours[0]
            out.append(dict(p=m.vertices[list(f.verts)] @ mat[:3, :3].T + mat[:3, 3], col=col))
    return out


def triangles(m):
    """Flatten the scene. Returns a list of per-triangle dicts in world space."""
    out = []
    nv = len(m.vertices)
    for node, mat in instances(m):
        nrm = mat[:3, :3]
        for f in m.faces[node.face_start:node.face_start + node.face_count]:
            if f.kind == FACE_LINE or max(f.verts) >= nv:
                continue
            p = m.vertices[list(f.verts)] @ mat[:3, :3].T + mat[:3, 3]
            n = m.normals[list(f.verts)] @ nrm.T
            ln = np.linalg.norm(n, axis=1, keepdims=True)
            n = n / np.where(ln == 0, 1, ln)
            tex = None
            wrap = (WRAP_REPEAT, WRAP_REPEAT)
            if 0 <= f.attribute < len(m.attributes):
                a = m.attributes[f.attribute]
                tex, wrap = a["texture"], (a["wrap_s"], a["wrap_t"])
                if tex not in m.textures:
                    tex = None
            col = np.full((len(f.verts), 4), 255.0)
            if any(c >= 0 for c in f.colours):
                for k, c in enumerate(f.colours):
                    if 0 <= c < len(m.colours):
                        col[k] = m.colours[c]
            elif tex is None and 0 <= f.material < len(m.materials):
                d = m.materials[f.material][1]
                if d < len(m.colours):
                    col[:] = m.colours[d]
            uv = np.asarray(f.uvs, float)
            for tri in ((0, 1, 2), (0, 2, 3))[:len(f.verts) - 2]:
                t = list(tri)
                out.append(dict(p=p[t], n=n[t], uv=uv[t], col=col[t], tex=tex, wrap=wrap))
    return out
