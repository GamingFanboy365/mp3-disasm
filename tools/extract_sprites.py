#!/usr/bin/env python3
"""Extract sprites and metasprites to PNG, with animations as GIF and JSON.

For each sprite file this writes, under <out>/<dir>/:

  <file>.png            single-frame sprites
  <file>_sheet.png      every frame, aligned on the hotspot
  <file>_fNN.png        individual frames (--frames)
  <file>_aNN.gif        each animation as the game's sequencer plays it
  <file>.json           frame rectangles, hotspots and animation steps
"""
from PIL import Image

from mp3 import cli, sprite

TICK_MS = 1000 / 60


def save_gif(s, anim, path):
    """GIF has one-bit alpha and 10 ms timing, so this is a preview only; the
    JSON keeps the exact values."""
    frames, times = [], []
    for st in anim:
        if st.duration == 0xFFFF and len(anim) > 1:       # hold/loop marker
            continue
        rgba = sprite.compose(s, st.frame, st.dx, st.dy)
        im = Image.fromarray(rgba).convert("RGB").quantize(255)
        im.paste(255, mask=Image.fromarray((rgba[..., 3] < 128).astype("uint8") * 255))
        frames.append(im)
        times.append(max(20, min(int(st.duration * TICK_MS), 10000)))
    if len(frames) > 1:
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=times,
                       loop=0, transparency=255, disposal=2)
        return True
    return False


def one(b, d, f, out, opts):
    if not sprite.is_sprite(b):
        return None
    s = sprite.parse(b)
    drawn = [x for x in s.frames if x.image is not None]
    if not drawn:
        return dict(frames=len(s.frames), empty=True)
    p = out / ("%03d" % d)
    p.mkdir(exist_ok=True)
    if len(s.frames) == 1:
        Image.fromarray(s.frames[0].image).save(p / ("%03d.png" % f))
    else:
        Image.fromarray(sprite.sheet(s)).save(p / ("%03d_sheet.png" % f))
        if opts["frames"]:
            for i, fr in enumerate(s.frames):
                if fr.image is not None:
                    Image.fromarray(fr.image).save(p / ("%03d_f%02d.png" % (f, i)))
    gifs = sum(save_gif(s, a, p / ("%03d_a%02d.gif" % (f, i))) for i, a in enumerate(s.animations))
    info = dict(
        bpp=s.bpp, colours=s.colours, palette=s.has_palette, flags=s.flags,
        frames=[dict(w=x.width, h=x.height, cx=x.cx, cy=x.cy) for x in s.frames],
        animations=[[dict(frame=t.frame, ticks=t.duration, dx=t.dx, dy=t.dy, flags=t.flags)
                     for t in a] for a in s.animations])
    cli.write_json(p / ("%03d.json" % f), info)
    return dict(frames=len(s.frames), animations=len(s.animations), gifs=gifs)


if __name__ == "__main__":
    ap = cli.parser(__doc__, "sprites")
    ap.add_argument("--frames", action="store_true", help="also write each frame separately")
    args = ap.parse_args()
    rom, out, res = cli.run(one, args, "sprites", dict(frames=args.frames))
    cli.write_json(out / "manifest.json", {"%03d/%03d" % k: v for k, v in res.items()})
    print("%s: %d sprites, %d frames, %d animations -> %s" % (
        rom.version, len(res), sum(r["frames"] for r in res.values()),
        sum(r.get("animations", 0) for r in res.values()), out))
