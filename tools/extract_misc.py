#!/usr/bin/env python3
"""Extract loose textures and fonts as PNG, and board layouts as JSON and maps."""
import numpy as np
from PIL import Image, ImageDraw

from mp3 import cli, misc

COLOURS = ["#9e9e9e", "#1e66ff", "#e53935", "#43a047", "#8e24aa", "#fb8c00", "#cfd8dc", "#fdd835",
           "#00acc1", "#d81b60", "#6d4c41", "#827717", "#3949ab", "#00897b", "#f06292", "#000000"]


def draw_board(b, size=900, pad=30):
    """Top view (x right, z down); circles carry the space type."""
    p = np.array([s["pos"] for s in b["spaces"]])[:, [0, 2]]
    lo, span = p.min(0), max(np.ptp(p, axis=0).max(), 1)
    q = (p - lo) / span * (size - 2 * pad) + pad
    im = Image.new("RGB", tuple(int(v) + pad for v in q.max(0)), "white")
    d = ImageDraw.Draw(im)
    for c in b["chains"]:
        if len(c) > 1:
            d.line([tuple(q[i]) for i in c], fill="#90a4ae", width=2)
    for (x, y), s in zip(q, b["spaces"]):
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=COLOURS[s["type"] % 16], outline="black")
        d.text((x, y), str(s["type"]), fill="white", anchor="mm")
    return im


def one(b, d, f, out, _):
    name = "%03d_%03d" % (d, f)
    if misc.is_font(b):
        n, g = misc.font_sheet(b)
        Image.fromarray(255 - np.minimum(g, 15) * 17).save(out / ("font_%s.png" % name))
        return dict(kind="font", glyphs=n)
    t = misc.texture(b)
    if t:
        Image.fromarray(t[1]).save(out / ("texture_%s.png" % name))
        return dict(kind="texture", format=t[0], width=t[1].shape[1], height=t[1].shape[0])
    m = misc.board(b)
    if m:
        cli.write_json(out / ("board_%s.json" % name), m)
        draw_board(m).save(out / ("board_%s.png" % name))
        return dict(kind="board", spaces=len(m["spaces"]), chains=len(m["chains"]))
    return None


if __name__ == "__main__":
    args = cli.parser(__doc__, "misc").parse_args()
    rom, out, res = cli.run(one, args, "misc")
    cli.write_json(out / "manifest.json", {"%d/%d" % k: v for k, v in res.items()})
    kinds = [v["kind"] for v in res.values()]
    print("%s: %d textures, %d board layouts, %d fonts -> %s" % (
        rom.version, kinds.count("texture"), kinds.count("board"), kinds.count("font"), out))
