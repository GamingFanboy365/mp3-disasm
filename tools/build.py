#!/usr/bin/env python3
"""Assemble and link the disassembly, then compare the result with the ROM."""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from mp3 import bootblock
from mp3.rom import VERSIONS

ROOT = Path(__file__).resolve().parent.parent
CROSS = next((p for p in (os.environ.get("CROSS"), "mips-linux-gnu-", "mips64-linux-gnu-",
                          "mips64-elf-", "mips-elf-") if p and shutil.which(p + "as")), None)
ASFLAGS = ["-EB", "-mabi=32", "-march=vr4300", "-mno-shared", "-G0", "-Iinclude"]


def sh(*cmd):
    r = subprocess.run([str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("%s\n%s" % (" ".join(map(str, cmd[:6])), r.stderr[:3000]))


def make_object(obj):
    src = ROOT / re.sub(r"^build/\w+/obj/", "", obj)[:-2]
    dst = ROOT / obj
    inputs = [src, ROOT / "tools/rsp.inc"] if src.name == "rsp.s" else [src]
    if dst.exists() and dst.stat().st_mtime > max(p.stat().st_mtime for p in inputs):
        return 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix == ".s":
        sh(CROSS + "as", *ASFLAGS, "-o", dst, src)
    else:
        sh(CROSS + "ld", "-EB", "-r", "-b", "binary", "-o", dst, src.relative_to(ROOT))
    return 1


def write_extra_symbols(objs, listed, path):
    """Main refers to overlay load addresses, which many overlays share, so
    splat defines no single symbol for them. Bind such names to the address
    they spell out."""
    r = subprocess.run([CROSS + "nm", "-A", *objs], cwd=ROOT, capture_output=True, text=True)
    undef, defined = set(), set()
    for line in r.stdout.splitlines():
        kind, name = line.split()[-2:]
        (undef if kind == "U" else defined).add(name)
    missing = sorted(undef - defined - listed)
    lines = []
    for name in missing:
        m = re.search(r"_([0-9A-F]{8})(?:_|$)", name)
        if m:
            lines.append("%s = 0x%s;\n" % (name, m.group(1)))
    path.write_text("".join(lines))


def build(version, jobs):
    b = ROOT / "build" / version
    ld = b / ("mp3_%s.ld" % version)
    objs = sorted(set(re.findall(r"(build/\S+?\.o)\(", ld.read_text())))
    with ThreadPoolExecutor(jobs) as pool:
        n = sum(pool.map(make_object, objs))
    elf, plain, final = b / ("mp3_%s.elf" % version), b / "built.plain.z64", b / ("mp3_%s.z64" % version)
    autos = [b / "undefined_syms_auto.txt", b / "undefined_funcs_auto.txt"]
    listed = {ln.split()[0] for a in autos for ln in a.read_text().splitlines() if ln.strip()}
    extra = b / "undefined_extra.txt"
    write_extra_symbols(objs, listed, extra)
    sh(CROSS + "ld", "-EB", "-T", ld, "-T", autos[0], "-T", autos[1], "-T", extra, "--no-check-sections", "--no-warn-mismatch",
       "-Map", b / ("mp3_%s.map" % version), "-o", elf)
    sh(CROSS + "objcopy", "-O", "binary", "--gap-fill", "0xFF", elf, plain)
    data = plain.read_bytes()
    data = bootblock.scramble(data, bootblock.find(data))
    final.write_bytes(data)
    want, got = VERSIONS[version]["sha1"], hashlib.sha1(data).hexdigest()
    ok = want == got
    print("%-5s %4d objects (%d assembled)  %s  %s" % (
        version, len(objs), n, got, "OK, matches" if ok else "MISMATCH, expected " + want))
    if not ok:
        ref = (b / "plain.z64").read_bytes()
        built = plain.read_bytes()
        bad = [i for i in range(0, min(len(ref), len(built)), 4) if ref[i:i + 4] != built[i:i + 4]]
        print("  size %X vs %X, %d differing words, first at %s" % (
            len(built), len(ref), len(bad), ", ".join("0x%X" % x for x in bad[:8])))
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("version", choices=VERSIONS, nargs="+")
    ap.add_argument("-j", "--jobs", type=int, default=os.cpu_count())
    args = ap.parse_args()
    if CROSS is None:
        sys.exit("no MIPS binutils found (apt install binutils-mips-linux-gnu)")
    sys.exit(0 if all([build(v, args.jobs) for v in args.version]) else 1)
