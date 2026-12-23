#!/usr/bin/env python3
"""Decode every HVQ picture in the ROM to PNG.

    tools/extract_backgrounds.py baserom.us.z64 -o build/us/assets/backgrounds

Writes bgNN.png for each background in the HVQ filesystem, previews/DDD_FFF.png
for the 128x96 pictures kept in MainFS, and manifest.json.
"""
import argparse
import hashlib
import json
import os
import struct
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp3 import fs, hvq  # noqa: E402
from mp3.rom import Rom  # noqa: E402

_rom = _out = None


def _init(path, out):
    global _rom, _out
    _rom, _out = Rom(path), Path(out)


def _background(job):
    index, entries = job
    d = _rom.data
    info = hvq.parse_info(d[entries[0][0]:entries[0][1]])
    book = hvq.Codebook(d[entries[1][0]:entries[1][1]])
    cols, rows = info["columns"], info["rows"]
    tw, th = info["tile_width"], info["tile_height"]
    tiles = entries[2:]
    if len(tiles) != cols * rows or (book.width, book.height) != (tw, th):
        raise ValueError("background %d: tile grid does not match its header" % index)
    img = np.zeros((rows * th, cols * tw, 4), np.uint8)
    for i, (a, b) in enumerate(tiles):
        y, x = divmod(i, cols)
        y = rows - 1 - y                       # tiles are stored bottom row first
        img[y * th:(y + 1) * th, x * tw:(x + 1) * tw] = hvq.decode(book, d[a:b])
    name = "bg%02d.png" % index
    Image.fromarray(img).convert("RGB").save(_out / name)
    return dict(file=name, index=index, rom=entries[0][0], rom_end=entries[-1][1],
                width=cols * tw, height=rows * th, **info,
                sha1=hashlib.sha1(img.tobytes()).hexdigest())


def _preview(job):
    (d, f), frame, codebook = job
    img = hvq.decode(hvq.Codebook(codebook), frame)
    name = "previews/%03d_%03d.png" % (d, f)
    Image.fromarray(img).convert("RGB").save(_out / name)
    return dict(file=name, dir=d, frame=f, codebook=f + 1, width=img.shape[1],
                height=img.shape[0], sha1=hashlib.sha1(img.tobytes()).hexdigest())


def _preview_jobs(rom):
    """A MainFS picture is a frame body immediately followed by its codebook."""
    for d, files in enumerate(fs.main_fs(rom)):
        prev = None
        for i, f in enumerate(files):
            b = f.read()
            if hvq.is_codebook(b):
                if prev is None or struct.unpack_from(">I", prev)[0] != len(prev):
                    raise ValueError("codebook %d/%d has no frame" % (d, i))
                yield (d, i - 1), prev, b
            prev = b


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("rom")
    ap.add_argument("-o", "--output")
    ap.add_argument("-j", "--jobs", type=int, default=os.cpu_count())
    a = ap.parse_args()
    rom = Rom(a.rom)
    out = Path(a.output or "build/%s/assets/backgrounds" % rom.version)
    (out / "previews").mkdir(parents=True, exist_ok=True)
    jobs = list(enumerate(hvq.background_directories(rom)))
    with Pool(a.jobs, _init, (a.rom, str(out))) as pool:
        bgs = pool.map(_background, jobs, 1)
        prev = pool.map(_preview, _preview_jobs(rom), 1)
    (out / "manifest.json").write_text(json.dumps(
        dict(version=rom.version, backgrounds=bgs, previews=prev), indent=1) + "\n")
    print("%s: %d backgrounds, %d preview pictures -> %s" % (rom.version, len(bgs), len(prev), out))


if __name__ == "__main__":
    main()
