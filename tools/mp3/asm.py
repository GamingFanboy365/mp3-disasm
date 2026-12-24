"""Read function lists back out of the splat output and ROM."""
import re
import struct
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
LABEL = re.compile(r"^nonmatching (\w+), 0x([0-9A-F]+)$")
FIRST = re.compile(r"^\s*/\* ([0-9A-F]+) ([0-9A-F]{8}) ")
AUTO = re.compile(r"^(func|D|jtbl|jpt|L)_[0-9A-F]{8}")


@dataclass
class Func:
    name: str
    rom: int
    vram: int
    size: int
    segment: str

    @property
    def named(self):
        return not AUTO.match(self.name)


def functions(version):
    """All functions of a version, in ROM order (needs a split asm/ tree)."""
    out = []
    cfg = (ROOT / "config" / version / "splat.yaml").read_text()
    for name in re.findall(r", asm, (\S+)\]", cfg):
        path = ROOT / "asm" / version / (name + ".s")
        cur = None
        for line in path.read_text().splitlines():
            m = LABEL.match(line)
            if m:
                cur = m
                continue
            if cur:
                m = FIRST.match(line)
                if m:
                    out.append(Func(cur[1], int(m[1], 16), int(m[2], 16), int(cur[2], 16),
                                    path.parent.name))
                    cur = None
    return sorted(out, key=lambda f: f.rom)


def masked(words):
    """Instruction words with link-time dependent fields cleared.

    Hardware registers (0xA4000000 up) stay: they never move, and often are all
    that tells two short library functions apart.
    """
    out, io = [], set()
    for w in words:
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        if op in (2, 3):
            w = op << 26
        elif op == 15:
            if w >> 8 & 0xFF == 0xA4:
                io.add(rt)
            else:
                io.discard(rt)
                w &= 0xFFFF0000
        elif op == 13 and rs in io:
            pass
        elif (op in (9, 13) or op >= 32) and rs not in (0, 29):
            w &= 0xFFFF0000
        out.append(w)
    return tuple(out)


def func_words(data, f):
    return struct.unpack_from(">%dI" % (f.size // 4), data, f.rom)


def references(words):
    """[(word index, kind, address)] for jal targets and lui/lo16 pairs."""
    hi, out = {}, []
    for i, w in enumerate(words):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        if op == 3:
            out.append((i, "jal", 0x80000000 | (w & 0x3FFFFFF) << 2))
        elif op == 15:
            hi[rt] = (w & 0xFFFF) << 16
        elif (op == 9 or op >= 32) and rs in hi:
            out.append((i, "lo", hi[rs] + (w & 0xFFFF) - ((w & 0x8000) << 1) & 0xFFFFFFFF))
            if op == 9 and rt != rs:
                hi.pop(rt, None)
        elif op == 0 and w & 0x3F == 0x21 and rs in hi and w >> 11 & 31 == rs:
            pass                       # addu at, at, index keeps the page
        elif op in (8, 9, 10, 11, 12, 13, 14) or 32 <= op < 40:
            hi.pop(rt, None)
        elif op == 0:
            hi.pop(w >> 11 & 31, None)
    return out
