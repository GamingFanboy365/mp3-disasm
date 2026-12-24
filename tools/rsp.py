#!/usr/bin/env python3
"""Disassemble the RSP microcode of a version into asm/<version>/main/rsp.s.

The block is byte-identical in every version and holds seven programs. A
graphics program loads overlays over parts of itself, so one address in
instruction memory can stand for several pieces of code; labels therefore carry
the name of the segment they are in.
"""
import hashlib
import struct
import sys
from pathlib import Path

from mp3.rom import MAIN_DELTA, Rom
from mp3.rsp_names import CROSS, NAMES

ROOT = Path(__file__).resolve().parent.parent
FIRST = struct.pack(">2I", 0x09000419, 0x20010FC0)
SIZE = 0x7030
SHA1 = "e7210e05ed20172e7a2e588cf7561848162a87c2"

# Command handlers, from the jump table in the data of each program.
F3DEX2 = {
    0x11C0: "G_DMA_IO", 0x1028: "G_TEXTURE", 0x104C: "G_POPMTX", 0x11D8: "G_GEOMETRYMODE",
    0x10F0: "G_MTX", 0x1038: "G_MOVEWORD", 0x1120: "G_MOVEMEM", 0x1FAC: "G_LOAD_UCODE",
    0x1000: "G_DL", 0x11EC: "G_ENDDL", 0x1194: "G_SPNOOP", 0x1030: "G_RDPHALF_1",
    0x1140: "G_SETOTHERMODE_L", 0x113C: "G_SETOTHERMODE_H", 0x102C: "G_TEXRECT",
    0x1200: "G_RDPHALF_2"}
F3D_RDP = {0x1214: "sync", 0x1210: "rdp", 0x124C: "G_SETSCISSOR", 0x1240: "G_RDPSETOTHERMODE",
           0x1220: "set_image"}
F3D = {**F3DEX2, **F3D_RDP, 0x14F8: "G_VTX", 0x1C80: "G_MODIFYVTX", 0x1C40: "G_CULLDL",
       0x1C68: "G_BRANCH_Z", 0x17BC: "G_TRI1", 0x17B4: "G_TRI2"}
REJ = {**F3DEX2, **F3D_RDP, 0x14CC: "G_VTX", 0x1C50: "G_MODIFYVTX", 0x1C14: "G_CULLDL",
       0x1C38: "G_BRANCH_Z", 0x1774: "G_TRI1", 0x1778: "G_TRI2"}
L3D = {**F3DEX2, 0x121C: "sync", 0x1218: "rdp", 0x1254: "G_SETSCISSOR", 0x1248: "G_RDPSETOTHERMODE",
       0x1228: "set_image", 0x1310: "G_VTX", 0x1B6C: "G_MODIFYVTX", 0x1B2C: "G_CULLDL",
       0x1B54: "G_BRANCH_Z", 0x15C8: "G_TRI1", 0x15B4: "G_TRI2", 0x1618: "G_LINE3D"}
S2D = {0x1090: "G_MOVEWORD", 0x10A4: "G_OBJ_MOVEMEM", 0x1FAC: "G_LOAD_UCODE", 0x1054: "G_DL",
       0x107C: "G_ENDDL", 0x11AC: "G_SPNOOP", 0x101C: "G_RDPHALF_1", 0x10B8: "G_SETOTHERMODE_L",
       0x10B4: "G_SETOTHERMODE_H", 0x1018: "G_TEXRECT", 0x1144: "sync", 0x1140: "rdp",
       0x11D8: "G_SETSCISSOR", 0x1170: "G_RDPSETOTHERMODE", 0x1128: "G_RDPHALF_2", 0x1150: "set_image",
       0x1B88: "G_OBJ_RECTANGLE", 0x16C8: "G_OBJ_SPRITE", 0x1024: "G_SELECT_DL",
       0x1558: "G_OBJ_LOADTXTR", 0x1B7C: "G_BG_1CYC", 0x1210: "G_BG_COPY", 0x10E8: "G_OBJ_RENDERMODE"}
AUDIO = {0x10EC: "A_SPNOOP", 0x139C: "A_ADPCM", 0x119C: "A_CLEARBUFF", 0x1A64: "A_ENVMIXER",
         0x11C8: "A_LOADBUFF", 0x17EC: "A_RESAMPLE", 0x1208: "A_SAVEBUFF", 0x127C: "A_SETVOL",
         0x1348: "A_DMEMMOVE", 0x1248: "A_LOADADPCM", 0x1C84: "A_MIXER", 0x12D4: "A_INTERLEAVE",
         0x1384: "A_SETLOOP"}


def graphics(ovl0, ovl1, start=0xF0):
    """Segments (name, offset, address, size) every graphics program has. The
    start-up code is overwritten by overlay 1, which holds more handlers;
    overlay 0 yields to another task or loads another microcode."""
    return [("start", 0, 0x1080, start), ("main", start, 0x1080 + start, 0xF80 - start),
            ("ovl0", 0xF80, 0x1000, ovl0), ("ovl1", 0xF80 + ovl0, 0x1000, ovl1)]


# short name, symbol, offset, segments, handlers, description
PROGRAMS = [
    ("rspboot", "rspbootTextStart", 0x0, [("text", 0, 0x04001000, 0xD0)], {}, "loads the program of a task"),
    ("f3dex2", "gspF3DEX2_fifoTextStart", 0xD0, graphics(0x98, 0x170) + [("ovl2", 0x1188, 0x12D8, 0x208)],
     F3D, "F3DEX2 2.08: the default for graphics"),
    ("f3dex2_non", "gspF3DEX2_NoN_fifoTextStart", 0x1460,
     graphics(0x98, 0x170) + [("ovl2", 0x1188, 0x12D8, 0x208)], F3D, "F3DEX2.NoN 2.08: models that ask for it"),
    ("f3dlx2_rej", "gspF3DLX2_Rej_fifoTextStart", 0x27F0, graphics(0x98, 0x178), REJ, "F3DLX2.Rej 2.08: models that ask for it"),
    ("s2dex2", "gspS2DEX2_fifoTextStart", 0x3980, graphics(0x98, 0x180, 0x100) + [("ovl3", 0x1198, 0x16C8, 0x728)],
     S2D, "S2DEX2 2.08: listed in the microcode table, but apparently never used"),
    ("l3dex2", "gspL3DEX2_fifoTextStart", 0x5240, graphics(0xA0, 0x170), L3D, "L3DEX2 2.08: lines, the fishing line of Hand, Line and Sinker"),
    ("aspmain", "n_aspMainTextStart", 0x63D0, [("text", 0, 0x04001080, 0xC60)], AUDIO, "audio synthesis"),
]

COP0 = ["SP_MEM_ADDR", "SP_DRAM_ADDR", "SP_RD_LEN", "SP_WR_LEN", "SP_STATUS", "SP_DMA_FULL", "SP_DMA_BUSY",
        "SP_SEMAPHORE", "DPC_START", "DPC_END", "DPC_CURRENT", "DPC_STATUS", "DPC_CLOCK", "DPC_BUFBUSY",
        "DPC_PIPEBUSY", "DPC_TMEM"]
SPECIAL3 = {0x20: "add", 0x21: "addu", 0x22: "sub", 0x23: "subu", 0x24: "and", 0x25: "or", 0x26: "xor",
            0x27: "nor", 0x2A: "slt", 0x2B: "sltu"}
SHIFT = {0: "sll", 2: "srl", 3: "sra"}
SHIFTV = {4: "sllv", 6: "srlv", 7: "srav"}
SIGNED = {8: "addi", 9: "addiu", 10: "slti", 11: "sltiu"}
UNSIGNED = {12: "andi", 13: "ori", 14: "xori"}
MEMORY = {0x20: "lb", 0x21: "lh", 0x23: "lw", 0x24: "lbu", 0x25: "lhu", 0x28: "sb", 0x29: "sh", 0x2B: "sw"}
REGIMM = {0: "bltz", 1: "bgez", 16: "bltzal", 17: "bgezal"}
VECTOR = {0x00: "vmulf", 0x01: "vmulu", 0x04: "vmudl", 0x05: "vmudm", 0x06: "vmudn", 0x07: "vmudh",
          0x08: "vmacf", 0x09: "vmacu", 0x0C: "vmadl", 0x0D: "vmadm", 0x0E: "vmadn", 0x0F: "vmadh",
          0x10: "vadd", 0x11: "vsub", 0x13: "vabs", 0x14: "vaddc", 0x15: "vsubc", 0x1D: "vsar",
          0x20: "vlt", 0x21: "veq", 0x22: "vne", 0x23: "vge", 0x24: "vcl", 0x25: "vch", 0x26: "vcr",
          0x27: "vmrg", 0x28: "vand", 0x29: "vnand", 0x2A: "vor", 0x2B: "vnor", 0x2C: "vxor", 0x2D: "vnxor"}
LANE = {0x30: "vrcp", 0x31: "vrcpl", 0x32: "vrcph", 0x33: "vmov", 0x34: "vrsq", 0x35: "vrsql", 0x36: "vrsqh"}
VMEMORY = {0: ("bv", 0), 1: ("sv", 1), 2: ("lv", 2), 3: ("dv", 3), 4: ("qv", 4), 5: ("rv", 4), 6: ("pv", 3),
           7: ("uv", 3), 8: ("hv", 4), 9: ("fv", 4), 11: ("tv", 4)}
ELEMENT = ["", ".x1", ".q0", ".q1", ".h0", ".h1", ".h2", ".h3"] + [".e%d" % i for i in range(8)]


def signed(x, bits):
    return x - (1 << bits) if x >> bits - 1 else x


def hexs(x):
    return "-0x%X" % -x if x < 0 else "0x%X" % x


def flow(w, pc):
    """Target of a branch or jump at pc, else None."""
    op = w >> 26
    if op in (2, 3):
        return (w & 0x3FFFFFF) << 2
    if op in (1, 4, 5, 6, 7):
        return pc + 4 + signed(w & 0xFFFF, 16) * 4
    return None


def decode(w, target):
    """Text of one instruction; target is the operand of a branch or jump."""
    op, rs, rt, rd, sa, fn = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31, w & 63
    simm = hexs(signed(w & 0xFFFF, 16))
    if w == 0:
        return "nop", ""
    if op == 0:
        if fn in SPECIAL3 and sa == 0:
            return SPECIAL3[fn], "$%d, $%d, $%d" % (rd, rs, rt)
        if fn in SHIFT and rs == 0:
            return SHIFT[fn], "$%d, $%d, %d" % (rd, rt, sa)
        if fn in SHIFTV and sa == 0:
            return SHIFTV[fn], "$%d, $%d, $%d" % (rd, rt, rs)
        if fn == 8 and not w & 0x1FFFC0:
            return "jr", "$%d" % rs
        if w == 13:
            return "break", ""
    elif op == 1 and rt in REGIMM:
        return REGIMM[rt], "$%d, %s" % (rs, target)
    elif op in (2, 3):
        return ("j", "jal")[op - 2], target
    elif op in (4, 5):
        return ("beq", "bne")[op - 4], "$%d, $%d, %s" % (rs, rt, target)
    elif op in (6, 7) and rt == 0:
        return ("blez", "bgtz")[op - 6], "$%d, %s" % (rs, target)
    elif op in SIGNED:
        return SIGNED[op], "$%d, $%d, %s" % (rt, rs, simm)
    elif op in UNSIGNED:
        return UNSIGNED[op], "$%d, $%d, 0x%X" % (rt, rs, w & 0xFFFF)
    elif op == 15 and rs == 0:
        return "lui", "$%d, 0x%X" % (rt, w & 0xFFFF)
    elif op in MEMORY:
        return MEMORY[op], "$%d, %s($%d)" % (rt, simm, rs)
    elif op == 16 and rs in (0, 4) and not w & 0x7FF and rd < 16:
        return ("mfc0", "mtc0")[rs == 4], "$%d, $%d # %s" % (rt, rd, COP0[rd])
    elif op == 18 and rs in (0, 4) and not w & 0x7F:
        return ("mfc2", "mtc2")[rs == 4], "$%d, v%d, %d" % (rt, rd, w >> 7 & 15)
    elif op == 18 and rs in (2, 6) and not w & 0x7FF and rd < 3:
        return ("cfc2", "ctc2")[rs == 6], "$%d, %s" % (rt, ("VCO", "VCC", "VCE")[rd])
    elif op == 18 and rs >= 16:
        vt = "v%d%s" % (rt, ELEMENT[rs & 15])
        if fn in VECTOR:
            return VECTOR[fn], "v%d, v%d, %s" % (sa, rd, vt)
        if fn in LANE:
            return LANE[fn], "v%d, %d, %s" % (sa, rd, vt)
    elif op in (0x32, 0x3A) and rd in VMEMORY:
        name, shift = VMEMORY[rd]
        return "ls"[op == 0x3A] + name, "v%d, %d, %s, $%d" % (
            rt, w >> 7 & 15, hexs(signed(w & 0x7F, 7) << shift), rs)
    raise ValueError("unknown RSP instruction %08X" % w)


class Program:
    def __init__(self, short, symbol, start, segments, handlers, text):
        self.short, self.symbol, self.start, self.text = short, symbol, start, text
        self.segments, self.handlers = segments, handlers
        self.size = sum(s[3] for s in segments)
        self.base = segments[0][2] & ~0xFFF
        # (segment name, address) -> label
        self.labels = {(seg, a | self.base & 0xFF000000): "%s_%s_%s" % (short, seg, name)
                       for seg, names in NAMES[short].items() for a, name in names.items() if name}
        assert len(set(self.labels.values())) == len(self.labels)
        self.commands = {}  # the same for command handlers
        for a, name in handlers.items():
            a |= self.base & 0xFF000000
            key = self.find("main" if len(segments) > 1 else "text", a), a
            self.commands[key] = "%s_cmd_%s" % (short, name)
            self.labels.setdefault(key, self.commands[key])

    def find(self, own, address):
        """Segment an address means when code of segment `own` uses it."""
        def holds(s):
            return s[2] <= address < s[2] + s[3]
        mine = next(s for s in self.segments if s[0] == own)
        if holds(mine):
            return own
        by_name = {s[0]: s for s in self.segments}
        for name in ("main", "ovl1"):
            if name in by_name and holds(by_name[name]):
                return name
        return None

    def label(self, own, address):
        seg = self.find(own, address)
        if seg is None or address & 3:
            return None
        key = (seg, address)
        if key not in self.labels:
            self.labels[key] = "%s_%s_%04X" % (self.short, seg, address & 0xFFFF)
        return self.labels[key]


def listing(code, rom_start):
    assert hashlib.sha1(code).hexdigest() == SHA1, "unexpected RSP microcode"
    out = ["# Generated by tools/rsp.py. Comments: ROM address, RAM address, instruction word.",
           '.include "tools/rsp.inc"', "", '.section .text, "ax"']
    end = 0
    for spec in PROGRAMS:
        p = Program(*spec)
        assert p.start == end
        end += p.size
        rows = []
        for seg, off, imem, size in p.segments:
            for i in range(0, size, 4):
                o = p.start + off + i
                w, pc = struct.unpack_from(">I", code, o)[0], imem + i
                goal = flow(w, pc)
                note = target = None
                if goal is not None:
                    if w >> 26 in (2, 3):
                        goal |= p.base & 0xFF000000
                    there = CROSS.get((p.short, seg, pc), seg)
                    target = p.label(there, goal)
                    assert target or w >> 26 not in (2, 3), hex(goal)
                    if w >> 26 not in (2, 3) and (target is None or p.find(there, goal) != seg and
                                                 {seg, p.find(there, goal)} != {"start", "main"}):
                        # the target is in another segment, or data-dependent: keep the distance
                        note, target = target, ". + 4 + (%s << 2)" % hexs(signed(w & 0xFFFF, 16))
                elif w >> 26 in (8, 9) and w >> 16 & 0x3FF in (31, 0x3FF & 31):
                    # a return address; the clipping code sets bit 15 of it as a flag
                    if seg == "ovl0" and w & 0xFFFF == 0x1084:
                        note = "in the program just loaded, after its first instruction"
                    elif w & 0x7000 == 0x1000:
                        note = p.label(seg, w & 0x7FFF | p.base & 0xFF000000)
                rows.append((seg, pc, o, w, target, note))
        out += ["", "# %s" % p.text, ".global %s" % p.symbol, "%s:" % p.symbol]
        assert set(p.labels) <= {row[:2] for row in rows}
        last = None
        for seg, pc, o, w, target, note in rows:
            full = "%s_%s" % (p.short, seg)
            if seg != last:
                out += ["", "rsp_segment %s, 0x%08X" % (full, pc)]
                last = seg
            for label in dict.fromkeys(d[seg, pc] for d in (p.commands, p.labels) if (seg, pc) in d):
                out.append("rsp_label %s, %s" % (label, full))
            name, args = decode(w, target)
            line = "    /* %X %08X %08X */  %-6s %s" % (rom_start + o, rom_start + o + MAIN_DELTA, w, name, args)
            out.append(line.rstrip() + (" # %s" % note if note else ""))
    assert end == SIZE
    return "\n".join(out) + "\n"


def find(data):
    """ROM address of the microcode."""
    o = data.index(FIRST)
    assert o % 4 == 0 and data.find(FIRST, o + 4) < 0
    return o


def write(version, data):
    o = find(data)
    path = ROOT / "asm" / version / "main/rsp.s"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(listing(data[o:o + SIZE], o))
    return path


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit("usage: rsp.py ROM\n\n" + __doc__)
    rom = Rom(sys.argv[1])
    print(write(rom.version, rom.data))
