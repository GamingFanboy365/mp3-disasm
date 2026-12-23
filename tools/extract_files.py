#!/usr/bin/env python3
"""Decompress every MainFS file and write a manifest describing each one."""
import hashlib

from mp3 import cli, hmf, sprite
from mp3.codec import NAMES
from mp3.fs import main_fs

EXT = {"model": "hmf", "motion": "mtnx", "skinned_motion": "mtsk", "hvq": "hvq",
       "sprite": "spr", "unknown": "bin"}


def classify(b):
    if hmf.is_hmf(b):
        return "model"
    if b[:4] == b"MTNX":
        return "motion"
    if b[:4] == b"MTSK":
        return "skinned_motion"
    if b[:4] == b"HVQ-":
        return "hvq"
    if sprite.is_sprite(b):
        return "sprite"
    return "unknown"


def one(b, d, f, out, _):
    kind = classify(b)
    p = out / ("%03d" % d)
    p.mkdir(exist_ok=True)
    name = "%03d.%s" % (f, EXT[kind])
    (p / name).write_bytes(b)
    return dict(path="%03d/%s" % (d, name), kind=kind, size=len(b),
                sha1=hashlib.sha1(b).hexdigest())


if __name__ == "__main__":
    args = cli.parser(__doc__, "files").parse_args()
    rom, out, res = cli.run(one, args, "files")
    fs = main_fs(rom)
    rows, count = [], {}
    for (d, f), r in res.items():
        r.update(dir=d, file=f, rom="0x%X" % fs[d][f].off, compression=NAMES[fs[d][f].ctype])
        rows.append(r)
        count[r["kind"]] = count.get(r["kind"], 0) + 1
    cli.write_json(out / "manifest.json", rows)
    print("%s: %d files -> %s  %s" % (rom.version, len(rows), out, count))
