#!/usr/bin/env python3
"""List MainFS files that no code or data names directly.

A file id is (dir << 16 | file). Ids are collected from

  * lui/addiu and lui/ori pairs in every text section, and
  * aligned words in every data section,

then each file is put in one of three classes:

  direct    some instruction pair or table word is exactly this id
  near      not named, but it follows a named id within the same directory by
            at most --span files, so `base + index` could reach it
  none      nothing names it or an id shortly before it

"near" and "none" mean "worth a look", not "proven unused". Ids that a helper
builds from separate directory and file arguments, a table index or a loop
counter are not seen. docs/unused-assets.md lists what survived a manual check.
"""
import argparse
import json
import struct
from collections import defaultdict
from pathlib import Path

from mp3.fs import main_fs
from mp3.rom import MAIN_DELTA, Rom


def collect(rom, sizes):
    d = rom.data
    refs = defaultdict(set)
    ok = lambda x: x >> 16 < len(sizes) and (x & 0xFFFF) < sizes[x >> 16]

    def text(a, b, seg):
        hi = {}
        for o in range(a, b, 4):
            w = struct.unpack_from(">I", d, o)[0]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op == 15:
                hi[rt] = (o, (w & 0xFFFF) << 16)
                if 0 < w & 0xFFFF < len(sizes):
                    refs[(w & 0xFFFF) << 16].add(("lui", seg, o))
            elif op in (9, 13) and rs in hi and o - hi[rs][0] <= 0x40:
                x = hi[rs][1] + (w & 0xFFFF)
                if x >> 16 and ok(x):
                    refs[x].add(("code", seg, o))

    def data(a, b, seg):
        for o in range(a + 3 & ~3, b - 3, 4):
            x = struct.unpack_from(">I", d, o)[0]
            if x >> 16 and ok(x):
                refs[x].add(("data", seg, o))

    table = rom.info["ovl_table"]
    cut = table & ~0xFFF
    text(0x1000, cut - 0x6000, "main")
    data(cut - 0x1000, rom.main_end, "main")
    for o in rom.overlays():
        delta = o.vram - o.rom_start
        text(o.rom_start, o.text_end - delta, "ovl_%02X" % o.index)
        data(o.data_start - delta, o.data_end - delta, "ovl_%02X" % o.index)
    return refs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("--span", type=int, default=16)
    ap.add_argument("--json", type=Path, help="write the full classification here")
    args = ap.parse_args()
    rom = Rom(args.rom)
    fs = main_fs(rom)
    sizes = [len(x) for x in fs]
    refs = collect(rom, sizes)
    named = defaultdict(set)
    for x, who in refs.items():
        if any(k != "lui" for k, _, _ in who):
            named[x >> 16].add(x & 0xFFFF)
        elif x & 0xFFFF == 0:
            named[x >> 16].add(0)            # a bare lui is a directory base
    res, total = {}, defaultdict(int)
    for d, n in enumerate(sizes):
        for f in range(n):
            if f in named[d]:
                c = "direct"
            elif any(0 < f - g <= args.span for g in named[d]):
                c = "near"
            else:
                c = "none"
            total[c] += 1
            res["%d/%d" % (d, f)] = dict(
                status=c, by=sorted({s for k, s, _ in refs.get(d << 16 | f, ())}))
    print("%s: %s" % (rom.version, dict(total)))
    for d, n in enumerate(sizes):
        miss = [f for f in range(n) if res["%d/%d" % (d, f)]["status"] == "none"]
        if miss:
            runs, s = [], miss[0]
            for a, b in zip(miss, miss[1:] + [None]):
                if b != a + 1:
                    runs.append(str(s) if s == a else "%d-%d" % (s, a))
                    s = b
            print("  dir %3d (%3d files): %s" % (d, n, " ".join(runs)))
    if args.json:
        args.json.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
