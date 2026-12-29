#!/usr/bin/env python3
"""Make the graphics and sounds of the GBA game from your own Mario Party 3 ROM.

    convert.py ROM -o build/gen

Any of the ROMs that this repository knows will do. The output holds Nintendo's
graphics and music: it is for your own use, do not share or commit it.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from mp3 import sprite                                              # noqa: E402
from mp3.fs import main_fs                                          # noqa: E402
from mp3.rom import Rom                                             # noqa: E402
import sound_from_rom as snd                                        # noqa: E402

PUZZLE = 64                              # directory of the puzzle's graphics
FONT = 0, 44
SONG_PUZZLE, SONG_TITLE, SONG_RECORD, SONG_OVER = 0x38, 0x10, 0x65, 0x6A
BANNER = 12                              # directory of the large lettering
WIDTHS = dict(us=0xA2D94, eu=0xA2C24, jp=0x9DD84, proto=0xA38E4)       # win_char_widths
WORDS = dict(TITLE_1="Mario Puzzle Party", TITLE_2="Advance", PAUSE="Pause", GAME_OVER="Game Over",
             TIME_UP="Time Up!", NEW_RECORD="New Record!", TOP_5="Top 5!")
CHARS = " !'+-.0123456789:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz<>^~"

# places on the screen; layout.h gets the ones that the game needs
BOARD = 76, 10
NEXT_BOX = 14, 18, 62, 66
SCORE_BOX = 146, 6, 234, 48
TIME_BOX = 146, 56, 234, 86
FACE = 165, 96
LIST_BOX = 10, 40, 142, 140
TITLE_FACE = 163, 64


def rgb555(c):
    c = np.asarray(c, np.uint32)
    c = np.minimum(31, (c * 31 + 127) // 255)
    return (c[..., 0] | c[..., 1] << 5 | c[..., 2] << 10).astype("<u2")


FLAT = set()                             # colours of drawn parts, kept exactly


def quantise_scene(im, colors):
    """A picture in the 15-bit colours of the GBA, dithered.

    Drawn parts keep their colours. The others are found by k-means, in which strong
    colours count more: otherwise the wide sky takes them all from the thin rainbow.
    """
    a = np.array(im).astype(float)
    ix = np.full(a.shape[:2], -1)
    flat = sorted(c for c in FLAT if (a == c).all(-1).any())
    n = colors - len(flat)
    for i, c in enumerate(flat):
        ix[(a == c).all(-1)] = n + i
    scale = np.sqrt([0.35, 0.45, 0.20])
    px = a[ix < 0]
    weight = 1 + 6 * (px.max(1) - px.min(1)) / 255
    pal = np.array(im.quantize(n).getpalette()[:n * 3], float).reshape(-1, 3)
    pal = np.vstack([pal, px[np.linspace(0, len(px) - 1, n - len(pal)).astype(int)]])
    for _ in range(25):
        near = (((px[:, None] - pal) * scale) ** 2).sum(-1).argmin(1)
        total = np.bincount(near, weight, n)
        for k in range(3):
            mean = np.bincount(near, weight * px[:, k], n) / np.maximum(total, 1e-9)
            pal[:, k] = np.where(total > 0, mean, pal[:, k])
    pal = np.round(pal * 31 / 255) * 255 / 31
    err = np.zeros((a.shape[0] + 1, a.shape[1] + 2, 3))
    for y in range(a.shape[0]):
        step = 1 if y % 2 == 0 else -1
        for x in range(a.shape[1])[::step]:
            if ix[y, x] >= 0:
                continue
            want = a[y, x] + 0.7 * err[y, x + 1]
            i = (((pal - want) * scale) ** 2).sum(1).argmin()
            ix[y, x] = i
            e = np.clip(want - pal[i], -24, 24)
            err[y, x + 1 + step] += e * 7 / 16
            err[y + 1, x + 1 - step] += e * 3 / 16
            err[y + 1, x + 1] += e * 5 / 16
            err[y + 1, x + 1 + step] += e / 16
    return ix, np.vstack([pal, np.array(flat, float).reshape(-1, 3)])


def quantise(im, colors, dither=True):
    """RGB image to indices 0..colors-1 and a palette."""
    d = Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE
    q = im.convert("RGB").quantize(colors, Image.Quantize.MEDIANCUT)
    q = im.convert("RGB").quantize(colors, palette=q, dither=d)
    p = np.array(q.getpalette()[:colors * 3] + [0] * (colors * 3), np.uint8)[:colors * 3]
    return np.array(q), p.reshape(-1, 3)


def with_holes(im, colors, dither=False):
    """RGBA image to indices, 0 = transparent, and a palette of colors + 1."""
    a = np.array(im.convert("RGBA"))
    solid = a[..., 3] >= 128
    px = a[solid][:, :3]
    if not len(px):
        return np.zeros(a.shape[:2], int), np.zeros((colors + 1, 3), np.uint8)
    q, p = quantise(Image.fromarray(px[None]), colors, dither)
    out = np.zeros(a.shape[:2], int)
    out[solid] = q[0] + 1
    return out, np.vstack([[[0, 0, 0]], p])


def tiles(ix, bpp):
    h, w = ix.shape
    t = ix.reshape(h // 8, 8, w // 8, 8).swapaxes(1, 2).reshape(-1, 64).astype(np.uint8)
    return t.tobytes() if bpp == 8 else (t[:, ::2] | t[:, 1::2] << 4).astype(np.uint8).tobytes()


def pad(im, w, h, x=0, y=0):
    out = Image.new("RGBA", (w, h))
    out.paste(im, (x, y))
    return out


class Art:
    def __init__(self, rom):
        self.fs = main_fs(rom)
        b = self.fs[FONT[0]][FONT[1]].read()
        start = int.from_bytes(b[8:12], "big")
        raw = np.frombuffer(b, np.uint8, offset=start)
        raw = raw[:len(raw) // 60 * 60].reshape(-1, 12, 5)
        self.glyphs = np.stack([raw >> 4, raw & 15], -1).reshape(-1, 12, 10)
        self.widths = rom.data[WIDTHS[rom.version]:][:256]
        # the Japanese ROM lacks the comma before the small letters
        self.small = BANNER, 36 if rom.version == "jp" else 37

    def sprite(self, d, i, frame=0):
        s = sprite.parse(self.fs[d][i].read())
        return Image.fromarray(s.frames[frame].image)

    @staticmethod
    def code(ch):
        return {" ": 0x20, "!": 0xC2, "'": 0x5C, "+": 0x3C, "-": 0x3D, ".": 0x85, ":": 0x7B,
                "~": 0xFF, "^": 0xFF, "<": 0xFF, ">": 0xFF}.get(ch, ord(ch))

    def glyph(self, ch):
        """A character of the message font: 0, 8 (half) or 15."""
        if ch == " ":
            return np.zeros((12, 10), np.uint8)
        g = self.glyphs[self.code(ch) - 0x30]
        if ch in "^<>":                  # the font has only the arrow down
            ys, xs = np.nonzero(g)
            a = g[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            a = a[::-1] if ch == "^" else a.T[:, ::-1] if ch == "<" else a.T
            g = np.zeros_like(g)
            y = (14 - a.shape[0]) // 2   # level with the middle of the capitals
            g[y:y + a.shape[0], :a.shape[1]] = a
        return g

    def width(self, ch):
        """How far the N64 moves on after a character."""
        return 10 if ch in "<>^~" else self.widths[self.code(ch)]

    def banner(self, text):
        """Lettering as banner_text_create sets it, with the same spacing."""
        parts, x = [], 0
        for ch in text:
            if ch == " ":
                x += 8
                continue
            if ch.isupper():
                im, step = self.sprite(BANNER, ord(ch) - ord("A")), 15
            elif ch.islower():
                im, step = self.sprite(BANNER, self.small[1] + ord(ch) - ord("a")), 10
            elif ch.isdigit():
                im, step = self.sprite(BANNER, self.small[1] + 97, int(ch)), 15
            else:
                im, step = self.sprite(BANNER, 26 + {"!": 1, "'": 5}[ch]), {"!": 15, "'": 8}[ch]
            parts.append((im.convert("RGBA"), x))
            x += step
        out = Image.new("RGBA", (parts[-1][1] + 16, 16))
        for im, x in parts:
            out.alpha_composite(im, (x, 0))
        return out.crop(out.getbbox()[:1] + (0,) + out.getbbox()[2:3] + (16,))


def grow(m, n=1):
    """Outline: the mask made n pixels fatter all around."""
    m = np.pad(m, n)
    for _ in range(n):
        p = np.pad(m, 1)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] \
            | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
    return m


def stamp(im, mask, x, y, color):
    FLAT.add(color)
    im.paste(Image.new("RGB", (mask.shape[1], mask.shape[0]), color), (x, y),
             Image.fromarray(mask.astype(np.uint8) * 255))


def panel(im, box, inside, alpha, rim=(56, 112, 232), light=(168, 208, 255), r=7):
    """A box with round corners and a blue rim."""
    x0, y0, x1, y1 = box
    FLAT.update((rim, light, (16, 24, 88)))
    over = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(over)
    d.rounded_rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), r + 1, (16, 24, 88, 255))
    d.rounded_rectangle((x0, y0, x1, y1), r, light + (255,))
    d.rounded_rectangle((x0 + 1, y0 + 1, x1, y1), r, rim + (255,))
    d.rounded_rectangle((x0 + 3, y0 + 3, x1 - 3, y1 - 3), r - 2, (16, 24, 88, 255))
    im.paste(over, (0, 0), over)
    fill = Image.new("L", im.size)
    ImageDraw.Draw(fill).rounded_rectangle((x0 + 4, y0 + 4, x1 - 4, y1 - 4), r - 3, 255)
    under = Image.composite(im_under(im), im, fill)
    im.paste(Image.blend(under, Image.new("RGB", im.size, inside), alpha), (0, 0), fill)


def im_under(im):
    return im.sky


CROWN = ["#....#....#", "##..###..##", "###.###.###", "###########", "###########",
         ".#########.", ".#########."]


def scene_sky(art):
    sky = art.sprite(PUZZLE, 0).convert("RGB").resize((240, 180), Image.Resampling.LANCZOS)
    im = sky.crop((0, 6, 240, 166))
    im.sky = im.copy()
    return im


def scene_game(art):
    im = scene_sky(art)
    x, y = BOARD
    panel(im, (x - 6, y - 6, x + 61, y + 145), (24, 24, 40), 1.0)
    grid = art.sprite(PUZZLE, 4).convert("RGBA")
    dark = Image.new("RGBA", grid.size, (24, 28, 56, 255))
    im.paste(Image.blend(dark, grid, 0.55).convert("RGB"), (x, y))
    panel(im, NEXT_BOX, (24, 28, 56), 0.85)
    word = art.banner("Next")
    im.paste(word, ((NEXT_BOX[0] + NEXT_BOX[2] + 1 - word.width) // 2, 1), word)
    panel(im, SCORE_BOX, (8, 72, 40), 0.9)
    crown = np.array([[c == "#" for c in r] for r in CROWN])
    stamp(im, grow(crown), SCORE_BOX[0] + 9, SCORE_BOX[1] + 9, (96, 56, 0))
    stamp(im, crown, SCORE_BOX[0] + 10, SCORE_BOX[1] + 10, (255, 208, 32))
    panel(im, TIME_BOX, (24, 28, 56), 0.85)
    return im


def scene_title(art):
    im = scene_sky(art)
    panel(im, LIST_BOX, (16, 24, 72), 0.85)
    return im


class Output:
    def __init__(self, path):
        self.path = path
        path.mkdir(parents=True, exist_ok=True)
        self.asm = ['    .section .rodata', '    .syntax unified']
        self.h = ["/* made by convert.py */", "#include <stdint.h>"]
        self.total = 0

    def add(self, name, data, kind="uint32_t"):
        data = data if isinstance(data, bytes) else data.tobytes()
        (self.path / (name + ".bin")).write_bytes(data)
        self.asm += ["    .balign 4", "    .global %s" % name, "%s:" % name,
                     '    .incbin "%s.bin"' % name]
        size = len(data) // {"uint32_t": 4, "uint16_t": 2, "uint8_t": 1, "int8_t": 1}[kind]
        self.h.append("extern const %s %s[%d];" % (kind, name, size))
        self.total += len(data)

    def define(self, name, value):
        self.h.append("#define %s %d" % (name, value))

    def close(self):
        (self.path / "assets.S").write_text("\n".join(self.asm) + "\n")
        (self.path / "assets.h").write_text("\n".join(self.h) + "\n")


def graphics(art, out):
    for name, im in (("title", scene_title(art)), ("game", scene_game(art))):
        ix, pal = quantise_scene(im, 128)
        t = np.frombuffer(tiles(ix + 128, 8), np.uint8).reshape(-1, 64)
        first, index = {}, []
        for x in t:
            index.append(first.setdefault(x.tobytes(), len(first)))
        out.add(name + "_tiles", b"".join(first))
        m = np.zeros((32, 32), "<u2")
        m[:20, :30] = np.array(index).reshape(20, 30)
        out.add(name + "_map", m, "uint16_t")
        out.add(name + "_pal", rgb555(pal), "uint16_t")

    faces, face_pals = [], []
    for i in range(8):
        im = art.sprite(PUZZLE, 5 + i)
        ix, pal = with_holes(pad(im, 56, 56, 3, 3), 63, True)
        faces.append(tiles(np.where(ix, ix + 64, 0), 8))
        face_pals.append(rgb555(pal))
    out.add("face_tiles", b"".join(faces))
    out.add("face_pals", np.array(face_pals), "uint16_t")

    font = []
    for ch in CHARS:
        m = np.zeros((14, 16), np.uint8)  # with an outline, so one dot up and left
        m[1:13, 1:11] = art.glyph(ch)
        edge = np.pad(grow(art.glyph(ch) > 0), ((0, 0), (0, 4)))
        v = np.select([m > 8, m > 0, edge], [1, 3, 2]).astype(np.uint8)
        font.append((v[:, ::2] | v[:, 1::2] << 4).astype(np.uint8).tobytes())
    out.add("font_glyphs", b"".join(font))
    out.add("font_widths", bytes(art.width(ch) for ch in CHARS), "uint8_t")
    rows = np.nonzero(art.glyph("H").any(1))[0]
    out.define("CAPITAL_MIDDLE", int(rows[0] + rows[-1] + 1) // 2)

    # words in large letters: an even number of tiles wide, the word in the middle
    strips = []
    for text in WORDS.values():
        im = art.banner(text)
        w = -(-im.width // 16) * 16
        strips.append(pad(im, w, 16, (w - im.width) // 2))
    row = Image.new("RGBA", (sum(im.width for im in strips), 16))
    x = 0
    for name, im in zip(WORDS, strips):
        out.define("WORD_%s" % name, x // 8 << 8 | im.width // 8)
        row.paste(im, (x, 0))
        x += im.width
    ix, pal = with_holes(row, 15)
    out.add("word_tiles", tiles(ix, 4))
    out.define("WORD_ROW", row.width // 8)
    out.add("word_pal", rgb555(pal), "uint16_t")

    # objects, in the order of the tile numbers in layout.h
    obj, pals, number = [], [], 0

    def put(name, ix):
        nonlocal number
        out.define("T_" + name, number)
        b = tiles(ix, 4)
        number += len(b) // 32
        obj.append(b)

    blocks = []
    flat = []
    for i in range(7):
        im = art.sprite(PUZZLE, 13 + i)
        ix, pal = with_holes(im, 15)
        pals.append(rgb555(pal))
        blocks.append(np.pad(ix, ((0, 2), (0, 2))))
        flat.append(np.pad(ix[::2], ((0, 1), (0, 2))))
    for n, group in (("BLOCK", blocks), ("FLAT", flat)):
        for i, ix in enumerate(group):
            if not i:
                put(n, ix)
            else:
                obj.append(tiles(ix, 4))
                number += len(obj[-1]) // 32
    ix, pal = with_holes(art.sprite(PUZZLE, 20), 15)
    pals.append(rgb555(pal))
    put("THWOMP", np.pad(ix, ((2, 2), (2, 2))))

    digits = [art.sprite(0, 49, i) for i in range(10)]
    strip = Image.new("RGBA", (192, 16))
    for i, im in enumerate(digits):
        strip.paste(im, (16 * i + 2, 2))
    strip.paste(art.sprite(PUZZLE, 31), (160, 2))
    ix, pal = with_holes(strip, 15)
    pals.append(rgb555(pal))
    for i in range(10):
        if not i:
            put("DIGIT", ix[:, :16])
        else:
            obj.append(tiles(ix[:, 16 * i:16 * i + 16], 4))
            number += 4
    put("PTS", ix[:, 160:192])

    shard = np.array(art.sprite(PUZZLE, 30)).astype(float)
    light = shard[..., :3].mean(-1)
    level = np.clip(np.round(light / max(light.max(), 1) * 14) + 1, 1, 15).astype(int)
    put("SHARD", np.pad(np.where(shard[..., 3] >= 128, level, 0), ((0, 1), (0, 1))))
    for i in range(7):
        a = np.array(art.sprite(PUZZLE, 13 + i).convert("RGB"), float).reshape(-1, 3)
        base = np.percentile(a, 70, axis=0) + 24
        pals.append(rgb555(np.vstack([[0, 0, 0], [np.minimum(255, base * (0.35 + k / 14 * 0.9))
                                                  for k in range(15)]])))
    out.add("obj_tiles", b"".join(obj))
    out.add("obj_pal", np.array(pals), "uint16_t")
    codes = np.zeros(128, "<u2")
    for i, ch in enumerate(CHARS):
        codes[ord(ch)] = i
    out.add("char_index", codes, "uint16_t")


def sounds(rom, out):
    for name, number, loud in (("song_puzzle", SONG_PUZZLE, 0.30), ("song_title", SONG_TITLE, 0.28),
                               ("song_record", SONG_RECORD, 0.30), ("song_over", SONG_OVER, 0.30)):
        s = snd.Song(rom, number, loud)
        out.add(name, s.data, "int8_t")
        out.define(name.upper() + "_FRAMES", s.frames)
        out.define(name.upper() + "_LOOP", -1 if s.loop is None else s.loop)
    fx = snd.Effects(rom)
    # the numbers which the puzzle passes to the N64 sound player
    jobs = [("clear%d" % i, (0x3F8, 0x400 + i)) for i in range(5)] + [
        ("garbage_land", (0x3F9,)), ("thwomp", (0x3FA,)), ("crush", (0x3FB,)),
        ("garbage", (0x3FC,)), ("place", (0x3FD,)), ("lose", (0x3FF,)),
        ("cursor", (1,)), ("decide", (2,))]
    names, data, table = [], b"", []
    for name, numbers in jobs:
        pcm = fx.render(*numbers)
        frames = -(-(len(pcm) + 40) // snd.PER_FRAME)
        table += [len(data), frames]
        data += snd.to_bytes(pcm, frames, 0.9 / max(0.25, np.abs(pcm).max()))
        names.append(name)
    out.add("effects", data + bytes(64), "int8_t")
    out.add("effect_table", np.array(table, "<u4"))
    out.h.append("enum { %s };" % ", ".join("FX_" + n.upper() for n in names))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("-o", "--out", type=Path, default=HERE / "build/gen")
    a = ap.parse_args()
    rom = Rom(a.rom)
    out = Output(a.out)
    for n, v in dict(BOARD_X=BOARD[0], BOARD_Y=BOARD[1],
                     NEXT_X=(NEXT_BOX[0] + NEXT_BOX[2]) // 2, NEXT_Y=(NEXT_BOX[1] + NEXT_BOX[3]) // 2,
                     FACE_X=FACE[0], FACE_Y=FACE[1], TITLE_FACE_X=TITLE_FACE[0],
                     TITLE_FACE_Y=TITLE_FACE[1], SCORE_X=SCORE_BOX[0], SCORE_Y=SCORE_BOX[1],
                     SCORE_RIGHT=SCORE_BOX[2], SCORE_BOTTOM=SCORE_BOX[3],
                     TIME_X=TIME_BOX[0], TIME_Y=TIME_BOX[1], TIME_RIGHT=TIME_BOX[2],
                     TIME_BOTTOM=TIME_BOX[3], LIST_X=LIST_BOX[0], LIST_RIGHT=LIST_BOX[2],
                     LIST_BOTTOM=LIST_BOX[3],
                     LIST_Y=LIST_BOX[1]).items():
        out.define(n, v)
    graphics(Art(rom), out)
    sounds(rom, out)
    out.close()
    print("%s: %d KB of graphics and sound" % (a.out, out.total // 1024))


if __name__ == "__main__":
    main()
