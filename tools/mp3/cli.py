"""Shared plumbing for the extraction scripts."""
import argparse
import json
from multiprocessing import Pool
from pathlib import Path

from .fs import main_fs
from .rom import Rom


def parser(doc, sub):
    ap = argparse.ArgumentParser(description=doc.strip().splitlines()[0])
    ap.add_argument("rom", help="Mario Party 3 ROM in any byte order (us, eu, jp or prototype)")
    ap.add_argument("-o", "--out", type=Path,
                    help="output directory (default build/<version>/assets/%s)" % sub)
    ap.add_argument("-d", "--dir", type=int, action="append",
                    help="only this MainFS directory (repeatable)")
    ap.add_argument("-j", "--jobs", type=int, default=None)
    return ap


_fs = None


def _init(path):
    global _fs
    _fs = main_fs(Rom(path))


def _call(job):
    fn, d, f, out, opts = job
    return d, f, fn(_fs[d][f].read(), d, f, out, opts)


def run(fn, args, sub, opts=None):
    """Call fn(data, dir, file, out, opts) for every MainFS file in parallel.

    Results that are not None are returned as {(dir, file): result}.
    """
    rom = Rom(args.rom)
    out = args.out or Path("build") / rom.version / "assets" / sub
    out.mkdir(parents=True, exist_ok=True)
    fs = main_fs(rom)
    dirs = args.dir if args.dir else range(len(fs))
    jobs = [(fn, d, f, out, opts) for d in dirs for f in range(len(fs[d]))]
    with Pool(args.jobs, _init, (args.rom,)) as pool:
        res = {(d, f): r for d, f, r in pool.imap_unordered(_call, jobs, 16) if r is not None}
    return rom, out, dict(sorted(res.items()))


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
