#!/usr/bin/env python3
"""Dump every message bank to text, and check that it re-encodes exactly.

    tools/extract_text.py baserom.us.z64 -o build/us/assets/text

<lang>.json  {"<file>": ["string", ...]}, lossless ({...} are control codes)
<lang>.txt   the same for reading: ids as file/index, kana marks combined
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp3 import fs, text                                            # noqa: E402
from mp3.rom import Rom                                             # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("-o", "--out", help="default: build/<version>/assets/text")
    a = ap.parse_args()
    rom = Rom(a.rom)
    out = Path(a.out or "build/%s/assets/text" % rom.version)
    out.mkdir(parents=True, exist_ok=True)
    failed = False
    for lang, off in rom.info["strings"].items():
        bank, readable, bad, unknown = {}, [], 0, set()
        for i, f in enumerate(fs.flat_fs(rom, off)):
            raw = f.read()
            strings = [text.decode(s, lang) for s in text.parse_file(raw)]
            if text.build_file([text.encode(s, lang) for s in strings]) != raw:
                bad += 1
            bank[str(i)] = strings
            for j, s in enumerate(strings):
                unknown.update(t for t, _ in text._TOKEN.findall(s) if t[:1] == "x")
                readable.append("== %d/%d\n%s\n" % (i, j, text.compose(s)))
        (out / (lang + ".json")).write_text(json.dumps(bank, ensure_ascii=False, indent=1), "utf-8")
        (out / (lang + ".txt")).write_text("\n".join(readable), "utf-8")
        failed |= bad > 0
        print("%s/%s: %d files, %d strings, %s%s" % (
            rom.version, lang, len(bank), sum(map(len, bank.values())),
            "round-trip OK" if not bad else "%d FILES DO NOT ROUND-TRIP" % bad,
            ", no glyph: " + " ".join(sorted(unknown)) if unknown else ""))
    return failed


if __name__ == "__main__":
    sys.exit(main())
