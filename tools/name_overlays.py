#!/usr/bin/env python3
"""Turn config/<version>/names/<overlay>.csv into overlay symbols for every version.

Each CSV has the columns address,name,status,note. Names are short and local to
the overlay; the full symbol is <prefix>_<name>, so that overlays never clash.
A name spreads to functions with the same body in other USA overlays, and then
to the other versions, where functions are paired in the same way as in
port_symbols.py (run that first). Functions that only exist in one version are
named in config/<version>/names/<overlay>.csv.

  name_overlays.py --check                 validate the CSV files
  name_overlays.py ROM_US [ROM ...]        write symbol_addrs.overlays.txt
"""
import argparse
import csv
import re
import sys
from collections import Counter, defaultdict

from mp3.asm import ROOT, func_words, functions, references
from mp3.match import MIN_WORDS, Matcher
from mp3.rom import Rom
from port_symbols import load

PREFIX = {"engine_party_board": "party", "engine_duel_board": "duel",
          "engine_minigame": "mgengine"}
VERSIONS = ("us", "eu", "jp", "proto")
RESIDENT_END = 0x800D6B70        # calls below this address go to the main segment


def read_names(version="us"):
    out, errors = {}, []
    for path in sorted((ROOT / "config" / version / "names").glob("*.csv")):
        rows, used = {}, {}
        for n, r in enumerate(csv.DictReader(path.open()), 2):
            where = "%s/%s:%d" % (version, path.name, n)
            try:
                addr = int(r["address"], 16)
            except (ValueError, TypeError, KeyError):
                errors.append("%s: bad address" % where)
                continue
            style = r"\w+" if path.stem == "main" else r"[a-z][a-z0-9_]*"
            if not re.fullmatch(style, r["name"] or ""):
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
    """{segment: {address: (name, status)}} including identical copies.

    body() hides addresses inside overlays, so "start process A" and "start
    process B" look the same. A copy is therefore only kept while the overlay
    functions both sides refer to have the same names. Where a body has several
    names, the most common one that fits is used.
    """
    known, refs = defaultdict(list), {}
    starts = {seg: {f.vram for f in funcs} for seg, funcs in segs.items()}

    def targets(seg, f):
        if (seg, f.vram) not in refs:
            refs[seg, f.vram] = [(i, p) for i, k, p in references(func_words(rom.data, f))
                                 if p in starts[seg] and p != f.vram]
        return refs[seg, f.vram]

    def agrees(seg, f, src_seg, src):
        mine, theirs = dict(targets(seg, f)), dict(targets(src_seg, src))
        for i in mine.keys() & theirs.keys():
            x, y = out[seg].get(mine[i]), out[src_seg].get(theirs[i])
            if x and y and x[0] != y[0]:
                return False
        return True

    for seg, rows in names.items():
        for f in segs[seg]:
            if f.vram in rows and f.size // 4 >= MIN_WORDS:
                known[body(rom, f)].append((rows[f.vram], seg, f))
    for group in known.values():
        n = Counter(row[0] for row, _, _ in group)
        group.sort(key=lambda g: -n[g[0][0]])
    out = {seg: dict(names.get(seg, {})) for seg in segs if seg != "main"}
    todo = []
    for seg in out:
        for i, f in enumerate(segs[seg]):
            if f.vram in out[seg] or (i == 0 and seg not in PREFIX) or f.size // 4 < MIN_WORDS:
                continue
            group = known.get(body(rom, f))
            if group:
                todo.append((seg, f, group))
    copied, refused = {}, set()
    while True:
        changed = False
        for seg, f, group in todo:
            if (seg, f.vram) in copied:
                row, src_seg, src = copied[seg, f.vram]
                if agrees(seg, f, src_seg, src):
                    continue
                refused.add((seg, f.vram, src_seg, src.vram))
                del copied[seg, f.vram], out[seg][f.vram]
                changed = True
            used = {n for n, _ in out[seg].values()} | {"entry"}
            for row, src_seg, src in group:
                if (row[0] not in used and (seg, f.vram, src_seg, src.vram) not in refused
                        and agrees(seg, f, src_seg, src)):
                    copied[seg, f.vram] = row, src_seg, src
                    out[seg][f.vram] = row
                    changed = True
                    break
        if not changed:
            return out, len(copied)


def port(src, dst, sa, sb, rows, outer, extra):
    """Names of the paired functions, plus the version's own hand-written ones."""
    target = Matcher(src.data, sa, dst.data, sb, outer).addresses()
    out = dict(extra)
    taken = {n for n, _ in extra.values()}
    for p in sorted(rows):
        q = target.get(p)
        if q is not None and q not in out and rows[p][0] not in taken:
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
    names, errors = {}, []
    for version in VERSIONS:
        names[version], bad = read_names(version)
        errors += bad
        segs = by_segment(version) if names[version] else {}
        for seg, rows in names[version].items():
            starts = {f.vram for f in segs.get(seg, ())}
            errors += ["%s/%s: %08X is not a function start" % (version, seg, a)
                       for a in rows if a not in starts]
            if seg in segs and segs[seg][0].vram in rows and seg not in PREFIX and seg != "main":
                errors.append("%s/%s: the entry point is named automatically" % (version, seg))
    if errors:
        sys.exit("\n".join(errors))
    if args.check or not args.roms:
        print("OK: %d names in %d files" % (
            sum(len(rows) for n in names.values() for rows in n.values()),
            sum(map(len, names.values()))))
        return
    src = Rom(args.roms[0])
    segs = by_segment("us")
    table, copies = spread(src, segs, names["us"])
    resident = load(ROOT / "config/us/symbol_addrs.txt")
    print("us: %d symbols, %d of them copies" % (write("us", segs, table), copies))
    for path in args.roms[1:]:
        dst = Rom(path)
        other = by_segment(dst.version)
        there = {n: a for a, (n, _) in load(
            ROOT / "config" / dst.version / "symbol_addrs.txt").items()}
        outer = {a: there[n] for a, (n, _) in resident.items() if n in there}
        extra = names[dst.version]
        ported = {s: port(src, dst, segs[s], other[s], table[s], outer, extra.get(s, {}))
                  for s in table if s in other}
        ported.update({s: rows for s, rows in extra.items() if s not in ported})
        print("%s: %d symbols" % (dst.version, write(dst.version, other, ported)))


if __name__ == "__main__":
    main()
