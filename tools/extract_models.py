#!/usr/bin/env python3
"""Extract HMF models as Wavefront OBJ plus textures, with PNG previews.

For each model this writes, under <out>/<dir>/:

  <file>_preview.png          rendered in its bind pose, or in the frame of its own
                              animation that shows most if nothing is visible at rest
  <file>/model.obj, .mtl      geometry in world space
  <file>/tex_NN.png           textures

--contact additionally writes contact_<dir>.png sheets of every preview.
"""
import numpy as np
from PIL import Image, ImageDraw

from mp3 import cli, gfx, hmf, motion, render


def write_obj(m, tris, folder):
    folder.mkdir(exist_ok=True)
    for i, t in m.textures.items():
        Image.fromarray(np.ascontiguousarray(t)).save(folder / ("tex_%02d.png" % i))
    obj, mtl, mats, n = ["mtllib model.mtl"], [], {}, 0
    for t in tris:
        col = tuple(int(c) for c in t["col"].mean(0)[:3])
        key = (t["tex"], col)
        if key not in mats:
            mats[key] = "m%d" % len(mats)
            mtl += ["newmtl " + mats[key], "Kd %.4f %.4f %.4f" % tuple(c / 255 for c in col)]
            if t["tex"] is not None:
                mtl.append("map_Kd tex_%02d.png" % t["tex"])
        obj.append("usemtl " + mats[key])
        for k in range(3):
            obj.append("v %.5g %.5g %.5g" % tuple(t["p"][k]))
            obj.append("vt %.5g %.5g" % (t["uv"][k][0], 1 - t["uv"][k][1]))
            obj.append("vn %.4f %.4f %.4f" % tuple(t["n"][k]))
        obj.append("f " + " ".join("%d/%d/%d" % (n + k, n + k, n + k) for k in (1, 2, 3)))
        n += 3
    (folder / "model.obj").write_text("\n".join(obj) + "\n")
    (folder / "model.mtl").write_text("\n".join(mtl) + "\n")


def moving_preview(b, m, opts, poses=24):
    """Models that are transparent or flat at rest: use the frame that shows the most."""
    mo = motion.embedded(b)
    best = None, 0, None
    for t in sorted({round(x) for x in np.linspace(0, mo.frames - 1, poses)}) if mo else ():
        q = motion.pose(m, mo, t)
        img = render.render(hmf.triangles(q), q.textures, opts["size"], opts["yaw"], opts["pitch"])
        if img is not None and img[..., 3].sum(dtype=int) > best[1]:
            best = img, img[..., 3].sum(dtype=int), t
    return best[0], best[2]


def one(b, d, f, out, opts):
    if not hmf.is_hmf(b):
        return None
    m = hmf.parse(b)
    tris = hmf.triangles(m)
    p = out / ("%03d" % d)
    p.mkdir(exist_ok=True)
    img = render.render(tris, m.textures, opts["size"], opts["yaw"], opts["pitch"], lines=hmf.lines(m))
    frame = None
    if img is None:
        img, frame = moving_preview(b, m, opts)
    if img is not None:
        Image.fromarray(img).save(p / ("%03d_preview.png" % f))
    if opts["obj"]:
        write_obj(m, tris, p / ("%03d" % f))
    extra = {} if frame is None else dict(preview_frame=frame)
    return dict(preview=img is not None, **extra, faces=len(m.faces), triangles=len(tris),
                vertices=len(m.vertices), textures=len(m.textures), bones=sum(map(len, m.skeletons.values())),
                nodes=len(m.nodes), names=m.strings, chunks=m.tags)


def contact(out, res, cell=128, cols=10):
    dirs = {}
    for (d, f), r in res.items():
        if r["preview"]:
            dirs.setdefault(d, []).append(f)
    for d, files in dirs.items():
        rows = -(-len(files) // cols)
        im = Image.new("RGB", (min(cols, len(files)) * cell, rows * (cell + 12)), "white")
        dr = ImageDraw.Draw(im)
        for i, f in enumerate(files):
            y, x = divmod(i, cols)
            t = Image.open(out / ("%03d/%03d_preview.png" % (d, f))).resize((cell, cell))
            im.paste(Image.fromarray(gfx.checkerboard(np.asarray(t))[..., :3]), (x * cell, y * (cell + 12)))
            dr.text((x * cell + 2, y * (cell + 12) + cell), "%d/%d" % (d, f), fill="black")
        im.save(out / ("contact_%03d.png" % d))


if __name__ == "__main__":
    ap = cli.parser(__doc__, "models")
    ap.add_argument("--size", type=int, default=256, help="preview size in pixels")
    ap.add_argument("--yaw", type=float, default=25)
    ap.add_argument("--pitch", type=float, default=15)
    ap.add_argument("--no-obj", dest="obj", action="store_false", help="previews only")
    ap.add_argument("--contact", action="store_true", help="also write contact sheets")
    args = ap.parse_args()
    rom, out, res = cli.run(one, args, "models",
                            dict(size=args.size, yaw=args.yaw, pitch=args.pitch, obj=args.obj))
    if args.contact:
        contact(out, res)
    cli.write_json(out / "manifest.json", {"%03d/%03d" % k: v for k, v in res.items()})
    print("%s: %d models, %d previews -> %s" % (
        rom.version, len(res), sum(r["preview"] for r in res.values()), out))
