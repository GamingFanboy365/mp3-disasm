#!/usr/bin/env python3
"""Turn config/us/names/<overlay>.csv into overlay symbols for every version.

Each CSV has the columns address,name,status,note. Names are short and local to
the overlay; the full symbol is <prefix>_<name>, so that overlays never clash.
A name spreads to functions with the same body in other USA overlays, and then to the other versions, where
functions are paired in the same way as in port_symbols.py.

  name_overlays.py --check                 validate the CSV files
  name_overlays.py ROM_US [ROM ...]        write symbol_addrs.overlays.txt
"""
import argparse
import csv
import re
import sys
from collections import Counter, defaultdict

from mp3.asm import ROOT, func_words, functions, masked, references
from mp3.rom import Rom
from port_symbols import pair

PREFIX = {"engine_party_board": "party", "engine_duel_board": "duel",
          "engine_minigame": "mgengine"}
NAMES = ROOT / "config/us/names"
RESIDENT_END = 0x800D6B70        # calls below this address go to the main segment
MIN_WORDS = 8                    # shorter bodies say too little to be matched


def read_names():
    out, errors = {}, []
    for path in sorted(NAMES.glob("*.csv")):
        rows, used = {}, {}
        for n, r in enumerate(csv.DictReader(path.open()), 2):
            where = "%s:%d" % (path.name, n)
            try:
                addr = int(r["address"], 16)
            except (ValueError, TypeError, KeyError):
                errors.append("%s: bad address" % where)
                continue
            if not re.fullmatch(r"[a-z][a-z0-9_]*", r["name"] or ""):
                errors.append("%s: bad name %r" % (where, r["name"]))
            if r["status"] not in ("solid", "inferred"):
                errors.append("%s: status must be solid or inferred" % where)
            if addr in rows or r["name"] in used:
                errors.append("%s: duplicate %s" % (where, r["name"]))
            rows[addr] = used[r["name"]] = r["name"]
            rows[addr] = (r["name"], r["status"])
        out[path.stem] = rows
    return out, errors


def by_segment(version):
    out = defaultdict(list)
    for f in functions(version):
        out[f.segment].append(f)
    return out


def body(rom, f):
    """The function's words with only the addresses inside overlays removed.

    Constants, structure offsets and addresses in the main segment stay, and a
    string is represented by its text, so two functions that merely look alike
    ("rope" against "step") are kept apart.
    """
    words = func_words(rom.data, f)
    out, delta = list(words), f.vram - f.rom
    hi = {}
    for i, w in enumerate(words):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        if op == 15:
            hi[rt] = i
        elif (op == 9 or op >= 32) and rs in hi:
            base = words[hi[rs]] & 0xFFFF
            addr = (base << 16) + (w & 0xFFFF) - ((w & 0x8000) << 1)
            if addr >= RESIDENT_END and addr >> 24 == 0x80:
                out[hi[rs]] = words[hi[rs]] & 0xFFFF0000
                out[i] = (w & 0xFFFF0000, text_at(rom.data, addr - delta))
        elif op in (2, 3):
            addr = 0x80000000 | (w & 0x3FFFFFF) << 2
            if f.vram <= addr < f.vram + f.size:
                out[i] = (op, addr - f.vram)
            elif addr >= RESIDENT_END:
                out[i] = op
        if op in (8, 9, 10, 11, 12, 13, 14) or 32 <= op < 40:
            if rt in hi and not (op == 9 and rt == rs):
                hi.pop(rt)
        elif op == 0 and w >> 11 & 31 in hi and w >> 11 & 31 != rs:
            hi.pop(w >> 11 & 31)
    return tuple(out)


def text_at(data, offset):
    if not 0 <= offset < len(data):
        return None
    raw = data[offset:offset + 64].split(b"\0")[0]
    return raw if len(raw) >= 3 and all(32 <= c < 127 or c in (9, 10) for c in raw) else None


def spread(rom, segs, names):
    """{segment: {address: (name, status)}} including identical copies."""
    known = {}
    for seg, rows in names.items():
        for f in segs[seg]:
            if f.vram in rows and f.size // 4 >= MIN_WORDS:
                known.setdefault(body(rom, f), rows[f.vram])
    out = {seg: dict(rows) for seg, rows in names.items()}
    copies = 0
    for seg, funcs in segs.items():
        if seg == "main":
            continue
        rows = out.setdefault(seg, {})
        used = {n for n, _ in rows.values()} | {"entry"}
        for i, f in enumerate(funcs):
            if f.vram in rows or (i == 0 and seg not in PREFIX) or f.size // 4 < MIN_WORDS:
                continue
            hit = known.get(body(rom, f))
            if hit and hit[0] not in used:
                rows[f.vram] = hit
                used.add(hit[0])
                copies += 1
    return out, copies


def port(src, dst, sa, sb, rows):
    wa = [func_words(src.data, f) for f in sa]
    wb = [func_words(dst.data, f) for f in sb]
    pairs = list(pair([masked(w) for w in wa], [masked(w) for w in wb]))
    target = {sa[i].vram: sb[j].vram for i, j in pairs}
    votes = defaultdict(Counter)
    for i, j in pairs:
        for (x, k, p), (y, l, q) in zip(references(wa[i]), references(wb[j])):
            if x == y and k == l == "jal" and p in rows:
                votes[p][q] += 1
    starts = {f.vram for f in sb}
    for p, v in votes.items():
        if len(v) == 1 and next(iter(v)) in starts:
            target[p] = next(iter(v))
    out, taken = {}, set()
    for p in sorted(rows):
        q = target.get(p)
        if q is not None and q not in taken:
            taken.add(q)
            out[q] = rows[p]
    return out


def write(version, segs, table):
    out = ["// Generated by tools/name_overlays.py from config/us/names and",
           "// config/overlays.csv - edit those, not this file."]
    count = 0
    for seg, funcs in segs.items():
        if seg == "main":
            continue
        rows = table.get(seg, {})
        for i, f in enumerate(funcs):
            name, status = rows.get(f.vram, (None, None))
            if i == 0 and seg not in PREFIX:
                name, status = "entry", "solid"
            if name:
                out.append("%s_%s = 0x%08X; // type:func segment:%s rom:0x%X%s" % (
                    PREFIX.get(seg, seg), name, f.vram, seg, f.rom,
                    " // inferred" if status == "inferred" else ""))
                count += 1
    (ROOT / "config" / version / "symbol_addrs.overlays.txt").write_text("\n".join(out) + "\n")
    return count


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("roms", nargs="*")
    args = ap.parse_args()
    names, errors = read_names()
    segs = by_segment("us")
    for seg, rows in names.items():
        starts = {f.vram for f in segs.get(seg, ())}
        errors += ["%s: %08X is not a function start" % (seg, a) for a in rows if a not in starts]
        first = segs[seg][0].vram if segs.get(seg) else None
        if first in rows and seg not in PREFIX:
            errors.append("%s: the entry point is named automatically" % seg)
    if errors:
        sys.exit("\n".join(errors))
    if args.check or not args.roms:
        print("OK: %d names in %d files" % (sum(map(len, names.values())), len(names)))
        return
    src = Rom(args.roms[0])
    table, copies = spread(src, segs, names)
    print("us: %d symbols, %d of them copies" % (write("us", segs, table), copies))
    for path in args.roms[1:]:
        dst = Rom(path)
        other = by_segment(dst.version)
        ported = {s: port(src, dst, segs[s], other[s], table[s]) for s in table if s in other}
        print("%s: %d symbols" % (dst.version, write(dst.version, other, ported)))


if __name__ == "__main__":
    main()
