#!/usr/bin/env python3
"""Measure progress for every version that has been set up and update README.md.

What is counted (and what is not):
  matching    the rebuilt ROM has the original SHA-1
  code        bytes of executable code, RSP microcode and alignment padding
              included, that the assembly holds as instructions, not raw data
  functions   functions with a real name instead of func_XXXXXXXX
  overlays    non-empty overlays whose purpose is known
  assets      MainFS files the tools decode: images, models, motions, layouts, fonts
This is a disassembly: nothing here measures decompiled C.
"""
import argparse
import hashlib
import json
import re

from mp3.asm import ROOT, functions
from mp3.rom import VERSIONS, Rom

ORDER = ["us", "eu", "jp", "proto"]
BEGIN, END = "<!-- progress:begin -->", "<!-- progress:end -->"
INSTRUCTION = re.compile(r"^\s*/\* [0-9A-F]+ [0-9A-F]{8} [0-9A-F]{8} \*/\s+[a-z]", re.M)
VIEWABLE = ("model", "sprite", "hvq", "codebook", "motion", "skinned_motion", "texture", "board", "font")


def code_bytes(v, cfg):
    files = re.findall(r", h?asm, (\S+)\]", cfg)
    return 4 * sum(len(INSTRUCTION.findall((ROOT / "asm" / v / (f + ".s")).read_text())) for f in files)


def measure(v):
    build = ROOT / "build" / v
    rom_path = build / ("mp3_%s.z64" % v)
    if not rom_path.exists():
        return None
    data = rom_path.read_bytes()
    ok = hashlib.sha1(data).hexdigest() == VERSIONS[v]["sha1"]
    rom = Rom(data)
    funcs = functions(v)
    text = sum(o.text_end - o.text_start for o in rom.overlays())
    cfg = (ROOT / "config" / v / "splat.yaml").read_text()
    text += int(re.search(r"\[0x([0-9A-F]+), data, main/main\]", cfg)[1], 16) - 0x1000
    names = re.findall(r"^  - name: (\S+)\n    type: code", cfg, re.M)[1:]
    known = sum(not re.fullmatch(r"ovl_[0-9A-F]{2}", n) for n in names)
    res = dict(matching=ok,
               code=[code_bytes(v, cfg), text],
               functions=[sum(f.named for f in funcs), len(funcs)],
               overlays=[known, len(names)])
    man = build / "assets/files/manifest.json"
    if man.exists():
        rows = json.loads(man.read_text())
        res["assets"] = [sum(r["kind"] in VIEWABLE for r in rows), len(rows)]
    return res


def bar(a, b, width=20):
    n = int(width * a / b)
    return "`%s` %.2f%%" % ("█" * n + "░" * (width - n), 100 * a / b)


def table(stats):
    vs = [v for v in ORDER if v in stats]
    out = ["| | " + " | ".join(VERSIONS[v]["title"] for v in vs) + " |",
           "|---|" + "---|" * len(vs),
           "| **Rebuilds byte-identical** | " + " | ".join(
               "✅ yes" if stats[v]["matching"] else "❌ no" for v in vs) + " |"]
    for key, label in (("code", "Code disassembled"), ("functions", "Functions named"),
                       ("overlays", "Overlays identified"), ("assets", "MainFS files decoded")):
        cells = []
        for v in vs:
            if key not in stats[v]:
                cells.append("n/a")
                continue
            a, b = stats[v][key]
            cells.append(bar(a, b) + "<br>%s / %s%s" % (
                format(a, ","), format(b, ","), " bytes" if key == "code" else ""))
        out.append("| **%s** | " % label + " | ".join(cells) + " |")
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--update", action="store_true", help="rewrite the README table")
    args = ap.parse_args()
    store = ROOT / "docs/progress.json"
    stats = json.loads(store.read_text()) if store.exists() else {}
    for v in ORDER:
        r = measure(v)
        if r:
            stats[v] = r
    t = table(stats)
    print(t)
    if args.update:
        store.write_text(json.dumps(stats, indent=1) + "\n")
        p = ROOT / "README.md"
        s = p.read_text()
        a, b = s.index(BEGIN) + len(BEGIN), s.index(END)
        p.write_text(s[:a] + "\n" + t + "\n" + s[b:])
