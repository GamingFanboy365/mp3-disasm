#!/usr/bin/env python3
"""Cut one mini-game out of your own ROM as a ROM that runs by itself.

    make_minigame_rom.py ROM --list
    make_minigame_rom.py ROM coconut-conk
    make_minigame_rom.py ROM 2 --characters peach,dk,yoshi,wario --difficulty 2
    make_minigame_rom.py ROM all -o some/directory

The new ROM starts at the mini-game's explanation screen, plays the mini-game
and then goes back to the start. Controllers that are not plugged in are played
by the computer. Boards, menus, the other mini-games, their files and the board
pictures are left out. docs/minigame-roms.md explains how it works.

The output holds the game's code and assets, so it is for your own use: do not
share it or commit it.
"""
import argparse
import csv
import re
import struct
import sys
from pathlib import Path

from find_unreferenced import collect
from mp3 import bootblock
from mp3.checksum import header_crc
from mp3.fs import main_fs, table
from mp3.rom import MAIN_DELTA, Rom

ROOT = Path(__file__).resolve().parent.parent
COUNT = 72
CHARACTERS = "mario luigi peach yoshi wario dk waluigi daisy".split()
# type byte of the mini-game table
KINDS = {0: "4 players", 1: "2 vs 2", 2: "1 vs 3", 3: "duel", 4: "battle",
         5: "item", 6: "Game Guy", 7: "other", 8: "Story Mode"}
TEAMS = {1: (0, 0, 1, 1), 2: (0, 1, 1, 1)}
BATTLE, GAME_GUY, STORY = 4, 6, 8
# flags of the scene that starts the loop, as the game itself passes them
FLAGS_INSTRUCTIONS, FLAGS_GAME = 0x82, 0x94
FLAG_FREE_PLAY, FLAG_FROM_ROOM, FLAG_SAVE_VALID = 0x0D, 0x1C, 0x2E
SAVE_MAGIC = 0x91
STAKE = 10                              # coins that player 1 bets with Game Guy

# directories used by the main segment, the explanation screen and the shared
# code: effects, characters, fonts, windows, banners, explanation pictures
COMMON_DIRS = tuple(range(14)) + (16, 17, 20, 23, 33)
SHARED_CODE = ("engine_minigame", "minigame_instructions")


def symbols(version):
    out = {}
    for p in sorted((ROOT / "config" / version).glob("symbol_addrs*.txt")):
        for m in re.finditer(r"^(\w+) = 0x([0-9A-Fa-f]+)", p.read_text(), re.M):
            out.setdefault(m[1], int(m[2], 16))
    return out


class Game:
    """One entry of the mini-game table."""

    def __init__(self, number, scene, kind, overlay, name):
        self.number, self.scene, self.kind = number, scene, kind
        self.overlay, self.name = overlay, name
        self.slug = re.sub(r"[^a-z0-9]+", "-", name.lower().replace("'", "").replace(".", "")).strip("-")


def games(rom):
    """{number: Game}, read from the table in the ROM."""
    pat = re.compile(b"".join(struct.pack(">I", i) + b"\x02.{15}" for i in range(1, 11)), re.S)
    base = pat.search(rom.data[:rom.main_end]).start()
    with open(ROOT / "config" / "overlays.csv", newline="") as f:
        names = {int(r[rom.version + "_index"]): r for r in csv.DictReader(f)
                 if r[rom.version + "_index"].strip()}
    out = {}
    for n in range(1, COUNT + 1):
        scene, kind = struct.unpack_from(">IB", rom.data, base + 20 * (n - 1))
        row = names[scene]
        if not row["name"].startswith("mg_"):
            continue                     # number 65 is not a mini-game
        name = row["description"].split(": ", 1)[-1]
        if n == COUNT:
            name = "Mario's Puzzle Party Pro"
        out[n] = Game(n, scene, kind, row["name"], name)
    return out


# -- code ---------------------------------------------------------------------

REG = {r: i for i, r in enumerate(
    "zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 "
    "s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra".split())}


class Asm:
    """Just enough of an assembler for the hook."""

    def __init__(self, base):
        self.base, self.words, self.labels, self.fix = base, [], {}, []

    def i(self, op, rs, rt, imm):
        self.words.append(op << 26 | REG[rs] << 21 | REG[rt] << 16 | imm & 0xFFFF)

    def r(self, funct, rd, rs, rt, shift=0):
        self.words.append(REG[rs] << 21 | REG[rt] << 16 | REG[rd] << 11 | shift << 6 | funct)

    def label(self, name):
        self.labels[name] = len(self.words)

    def nop(self):
        self.words.append(0)

    def li(self, rt, v):
        self.i(9, "zero", rt, v)

    def branch(self, op, rs, rt, label):          # beq 4, bne 5; delay slot is a nop
        self.fix.append((len(self.words), label))
        self.i(op, rs, rt, 0)
        self.nop()

    def jump(self, target, link=False):
        self.words.append((3 if link else 2) << 26 | (target & 0x0FFFFFFF) >> 2)

    def call(self, target, a0=None, a1=None):
        if a1 is not None:
            self.li("a1", a1)
        self.jump(target, link=True)
        if a0 is None:
            self.nop()
        else:
            self.li("a0", a0)

    def mem(self, op, rt, addr):                  # lbu 36, sb 40, sh 41, sw 43
        self.i(15, "zero", "at", (addr + 0x8000) >> 16)
        self.i(op, "at", rt, addr)

    def store(self, op, addr, v):
        if v:
            self.li("t0", v)
        self.mem(op, "t0" if v else "zero", addr)

    def code(self):
        for at, label in self.fix:
            self.words[at] |= (self.labels[label] - at - 1) & 0xFFFF
        return struct.pack(">%dI" % len(self.words), *self.words)


def hook(sym, base, game, start, flags, characters, difficulty, explain, top5):
    """Runs at the top of scene_goto(scene, event, flags).

    Every scene change except the one into the mini-game becomes a fresh start,
    so wherever the game wants to go afterwards it ends up here again.
    """
    a = Asm(base)
    if start != game.scene:
        a.li("t0", game.scene)
        a.branch(4, "a0", "t0", "go")
    a.i(9, "sp", "sp", -0x20)
    a.i(43, "sp", "ra", 0x18)
    # an empty or foreign save has no valid records, which some games show
    a.mem(36, "t0", sym["save_common_data"])
    a.li("t1", SAVE_MAGIC)
    a.branch(5, "t0", "t1", "reset")
    a.call(sym["save_flag_get"], FLAG_SAVE_VALID)
    a.branch(4, "v0", "zero", "reset")
    a.call(sym["save_write_common"], 1)           # keeps a new record
    a.branch(4, "zero", "zero", "keep")
    a.label("reset")
    a.call(sym["save_set_defaults"])
    a.call(sym["save_flag_set"], FLAG_SAVE_VALID)  # not done without a save chip
    if top5:
        for i in LOWER_PLACES:
            a.store(41, sym["save_common_data"] + 2 + 2 * i, 0)
    a.label("keep")
    a.call(sym["players_init"])
    a.call(sym["save_flag_set"], FLAG_FREE_PLAY)
    a.call(sym["save_flag_set"], FLAG_FROM_ROOM)
    for p in range(4):
        rec = sym["player_data"] + 0x38 * p
        a.store(40, rec, TEAMS.get(game.kind, (0, 1, 2, 3))[p])
        a.store(40, rec + 1, difficulty)
        a.store(40, rec + 3, characters[p])
    if game.kind == GAME_GUY:
        a.store(41, sym["player_data"] + 6, STAKE)
    a.store(40, sym["minigame_current"], game.number)
    a.store(40, sym["minigame_current"] + 3, 0 if explain else 1)
    # The explanation of a battle mini-game has no host, and crashes, unless some
    # scene comes before it.
    depth = 1 if game.kind == BATTLE and explain else 0
    a.store(41, sym["scene_history_depth"], depth)
    for i in range(depth + 1):
        a.store(43, sym["scene_history"] + 8 * i, start)
        a.store(43, sym["scene_history"] + 8 * i + 4, flags)  # event 0, then the flags
    a.i(35, "sp", "ra", 0x18)
    a.i(9, "sp", "sp", 0x20)
    a.li("a0", start)
    a.li("a1", 0)
    a.li("a2", flags)
    a.label("go")
    return a


# -- Mario's Puzzle Party Pro ---------------------------------------------------

BEST = 8                               # save value with the best score
LOWER_PLACES = (0, 1, 2, 3)            # records of other mini-games, free in this ROM
ROW = 16                               # pixels between two places


class ProPatch:
    """Keeps the five best scores and shows them beside the board.

    The game has one process that shows the best score. Five of them are started
    instead of one, and each takes its score and its line from a counter.
    """

    def __init__(self, rom, out, sym, moved, base, endless):
        self.rom, self.out, self.sym = rom, out, sym
        o = rom.overlays()[31]
        self.delta = o.vram - o.rom_start          # address to offset in the old ROM
        self.shift = moved[31][0] - o.rom_start    # and from there to the new one
        self.end = o.text_end
        name = "mg_marios_puzzle_party_"
        show, finish = sym[name + "best_score_process"], sym[name + "main_process"]
        timer = sym[name + "timer_process"]
        jal = lambda f: 3 << 26 | (sym[f] & 0x0FFFFFFF) >> 2

        get = self.find(show, jal("save_value_get"), 0x24040008)         # li a0, 8
        # the position of the "pts" sprite's parent: y = 30 is set in the delay slot
        put = self.find(show, jal("spr_set_position"), 0x2407001E)
        slt = self.find(put, 0x02A3102A)                                 # slt v0, s5, v1
        # lui v1 and lw v1 in front of it load the score
        hi, lo = self.word(slt - 8), self.word(slt - 4)
        if hi >> 16 != 0x3C03 or lo >> 16 != 0x8C63:
            raise ValueError("score not found")
        low = lo & 0xFFFF
        self.score = ((hi & 0xFFFF) << 16) + low - (0x10000 if low & 0x8000 else 0)
        lui = 0x3C040000 | show + 0x8000 >> 16
        start = self.find(o.text_start, lui, 0x24840000 | show & 0xFFFF)
        create = self.find(start, jal("obj_process_create"))
        store = self.find(finish, jal("save_value_get"), 0x24040008)

        a = self.a = Asm(base)
        a.label("count")
        a.nop()
        a.label("first")
        a.nop()
        self.count, self.first = base, base + 4
        self.patch(create, self.routine(self.start_five))
        self.patch(get, self.routine(self.pick_score))
        self.patch(put, self.routine(self.pick_line))
        self.patch(slt - 8, self.routine(self.is_new_best))
        self.write(slt - 4, 0)
        self.write(slt, 0)
        self.patch(store, self.routine(self.insert))
        if endless:
            self.write(self.find(timer, 0x2442FFFF), 0x24420000)         # clock stands still
            # a full board ends the round, so the score has to count then
            for at in (show, finish):
                at = self.find(at, 0x2402FFFF)                           # li v0, -1
                while self.word(at + 4) not in (0x10620000 | self.word(at + 4) & 0xFFFF,
                                                0x50620000 | self.word(at + 4) & 0xFFFF):
                    at = self.find(at + 4, 0x2402FFFF)
                self.write(at + 4, 0)                                    # beq(l) v1, v0

    def word(self, at):
        return self.rom.u32(at - self.delta)

    def write(self, at, w):
        struct.pack_into(">I", self.out, at - self.delta + self.shift, w)

    def find(self, at, *words):
        for x in range(at, self.end, 4):
            if all(self.word(x + 4 * i) == w for i, w in enumerate(words)):
                return x
        raise ValueError("code of Puzzle Party Pro not found")

    def patch(self, at, target):
        self.write(at, 3 << 26 | (target & 0x0FFFFFFF) >> 2)

    def routine(self, body):
        at = self.a.base + 4 * len(self.a.words)
        body(self.a)
        return at

    def start_five(self, a):                       # for obj_process_create(f, 0x4001, 0, 0)
        a.i(9, "sp", "sp", -0x28)
        a.i(43, "sp", "ra", 0x20)
        a.i(43, "sp", "s0", 0x1C)
        a.i(43, "sp", "a0", 0x18)
        a.li("s0", 1 + len(LOWER_PLACES))
        a.mem(43, "zero", self.count)
        a.label("again")
        a.i(35, "sp", "a0", 0x18)
        a.li("a1", 0x4001)
        a.li("a2", 0)
        a.call(self.sym["obj_process_create"])
        a.i(9, "s0", "s0", -1)
        a.branch(5, "s0", "zero", "again")
        a.i(35, "sp", "ra", 0x20)
        a.i(35, "sp", "s0", 0x1C)
        a.r(8, "zero", "ra", "zero")
        a.i(9, "sp", "sp", 0x28)

    def pick_score(self, a):                       # for save_value_get(8)
        a.mem(35, "t0", self.count)
        a.nop()
        a.branch(4, "t0", "zero", "best")
        a.i(9, "t0", "a0", -1)
        a.label("best")
        a.jump(self.sym["save_value_get"])
        a.nop()

    def pick_line(self, a):                        # for spr_set_position(group s7, 0, x, 30)
        a.mem(35, "t0", self.count)
        a.nop()
        a.branch(5, "t0", "zero", "lower")
        a.mem(43, "s7", self.first)
        a.label("lower")
        a.li("t1", ROW)
        a.r(24, "zero", "t0", "t1")                # mult
        a.r(18, "t1", "zero", "zero")              # mflo
        a.r(33, "a3", "a3", "t1")
        a.i(9, "t0", "t0", 1)
        a.mem(43, "t0", self.count)
        a.jump(self.sym["spr_set_position"])
        a.nop()

    def is_new_best(self, a):                      # only the first line follows the score
        a.mem(35, "v1", self.score)
        a.mem(35, "t0", self.first)
        a.li("v0", 0)
        a.branch(5, "t0", "s7", "not_first")
        a.r(42, "v0", "s5", "v1")                  # slt
        a.label("not_first")
        a.r(8, "zero", "ra", "zero")
        a.nop()

    def insert(self, a):                           # for save_value_get(8) after the round
        values = self.sym["save_common_data"] + 2
        a.mem(35, "t1", self.score)
        a.mem(37, "v0", values + 2 * BEST)
        for i in (BEST,) + LOWER_PLACES:
            a.mem(37, "t3", values + 2 * i)
            a.nop()
            a.r(42, "t4", "t3", "t1")
            a.branch(4, "t4", "zero", "next%d" % i)
            a.mem(41, "t1", values + 2 * i)
            a.r(33, "t1", "t3", "zero")
            a.label("next%d" % i)
        a.r(8, "zero", "ra", "zero")
        a.nop()


# -- layout -------------------------------------------------------------------

def address_loads(d, start, end, targets):
    """[(lui offset, addiu/ori offset, address)] for the wanted addresses."""
    hi, out = {}, []
    for p in range(start, end, 4):
        w, = struct.unpack_from(">I", d, p)
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        if op == 15:
            hi[rt] = (p, (w & 0xFFFF) << 16)
        elif op in (9, 13) and rs in hi and p - hi[rs][0] <= 0x80:
            low = w & 0xFFFF
            x = hi[rs][1] + low - (0x10000 if op == 9 and low & 0x8000 else 0)
            if x in targets:
                out.append((hi[rs][0], p, x))
    return out


def pack_fs(rom, keep):
    """MainFS with the same numbering; files that are not kept become empty."""
    d, base = rom.data, rom.info["mainfs"]
    empty = struct.pack(">III", 4, 0, 0)          # 4 stored bytes
    # a file reaches at most to whatever comes next
    marks = sorted({f.off for x in main_fs(rom) for f in x} | set(table(d, base))
                   | {v for v in [min(rom.info["strings"].values()), rom.info["extrafs"]] if v})
    follows = dict(zip(marks, marks[1:]))
    dirs = []
    for i, files in enumerate(main_fs(rom)):
        places, body, seen = [], bytearray(), {}
        size = 4 + 4 * len(files)
        for j, f in enumerate(files):
            raw = empty
            if keep is None or (i, j) in keep:
                raw = d[f.off:follows[f.off]]
            if raw not in seen:
                seen[raw] = size + len(body)
                body += raw + bytes(-len(raw) % 4)
            places.append(seen[raw])
        dirs.append(struct.pack(">%dI" % (1 + len(places)), len(places), *places) + bytes(body))
    out, at = bytearray(struct.pack(">I", len(dirs))), 4 + 4 * len(dirs)
    for x in dirs:
        out += struct.pack(">I", at)
        at += len(x)
    return bytes(out) + b"".join(dirs)


def build(rom, game, characters=(0, 1, 2, 3), difficulty=0, explain=True, keep=None,
          top5=True, endless=False, extra=None):
    """Returns the new ROM. `keep` is a set of (directory, file) or None for all."""
    d, sym, info = rom.data, symbols(rom.version), rom.info
    direct = game.kind in (GAME_GUY, STORY)
    instructions = next(o for o, n in overlay_names(rom).items() if n == "minigame_instructions")
    start, flags = (game.scene, FLAGS_GAME) if direct else (instructions, FLAGS_INSTRUCTIONS)

    out = bytearray(d[:rom.main_end])

    def align(n=16):
        out.extend(bytes(-len(out) % n))

    # overlays: the mini-game, the explanation and the shared code of both
    names = overlay_names(rom)
    wanted = {game.scene} | {i for i, n in names.items() if n == "engine_minigame"}
    if not direct:
        wanted |= {i for i, n in names.items() if n in ("minigame_instructions", "engine_party_board")}
    moved = {}
    for o in rom.overlays():
        if o.index in wanted:
            align()
            moved[o.index] = (len(out), len(out) + o.rom_end - o.rom_start)
            out += d[o.rom_start:o.rom_end]
        struct.pack_into(">II", out, info["ovl_table"] + 36 * o.index, *moved.get(o.index, (0, 0)))

    # asset regions, in their old order; the board pictures are not copied
    base = {}
    regions = sorted([info["mainfs"], min(info["strings"].values()), info["hvq"],
                      info["mbf0"], info["sbf0"], info["fxd0"]] + [x for x in [info["extrafs"]] if x])
    for at, end in zip(regions, regions[1:] + [len(d.rstrip(b"\xff"))]):
        if at == info["hvq"]:
            continue
        align()
        new = len(out)
        out += pack_fs(rom, keep) if at == info["mainfs"] else d[at:end]
        base[at] = new
        if at == min(info["strings"].values()):
            base.update({x: new + x - at for x in info["strings"].values()})
    for hi, lo, x in address_loads(d, 0x1000, rom.main_end, base):
        ori = d[lo] >> 2 == 13
        struct.pack_into(">H", out, hi + 2, base[x] + (0 if ori else 0x8000) >> 16)
        struct.pack_into(">H", out, lo + 2, base[x] & 0xFFFF)

    # the hook replaces a scrambled routine for the 64DD that nothing calls
    block = bootblock.find(d)
    pro = game.number == COUNT and top5
    a = hook(sym, block + MAIN_DELTA, game, start, flags, characters, difficulty, explain, pro)
    goto = sym["scene_goto"] - MAIN_DELTA
    a.words += struct.unpack_from(">2I", d, goto)
    a.jump(sym["scene_goto"] + 8)
    a.nop()
    code = a.code()
    if pro:
        code += ProPatch(rom, out, sym, moved, block + MAIN_DELTA + len(code), endless).a.code()
    if extra:
        code += extra(out, block + MAIN_DELTA + len(code), sym)
    if len(code) > bootblock.SIZE:
        raise ValueError("hook does not fit")
    out[block:block + bootblock.SIZE] = code + bytes(bootblock.SIZE - len(code))
    struct.pack_into(">2I", out, goto, 2 << 26 | (block + MAIN_DELTA & 0x0FFFFFFF) >> 2, 0)

    allow_no_save(out, rom, sym)

    out[0x20:0x34] = game.name.upper().encode("ascii", "replace")[:20].ljust(20)
    size = 0x400000
    while size < len(out):
        size += 0x400000
    out += b"\xff" * (size - len(out))
    struct.pack_into(">II", out, 0x10, *header_crc(out))
    return bytes(out)


def needed_files(rom, game):
    """The files of the main archive that the mini-game may load.

    That is every directory which the code or data of the mini-game, the
    explanation screen or the shared mini-game code names, and COMMON_DIRS.
    Single files would not do: some file numbers are worked out by the code. Some
    mini-games also hand directory and file to a routine of their own as two
    numbers, so every first argument that could be a directory counts as one.
    """
    sizes = [len(x) for x in main_fs(rom)]
    if not hasattr(rom, "file_refs"):
        rom.file_refs = collect(rom, sizes)
    names = overlay_names(rom)
    ours = {"ovl_%02X" % i for i, n in names.items() if i == game.scene or n in SHARED_CODE}
    dirs = set(COMMON_DIRS)
    for x, users in rom.file_refs.items():
        for _, segment, _ in users:
            if segment in ours:
                dirs.add(x >> 16)
    o = rom.overlays()[game.scene]
    for w, in struct.iter_unpack(">I", rom.data[o.rom_start:o.rom_end & ~3]):
        if w >> 16 == 0x2404 and w & 0xFFFF < len(sizes):          # addiu $a0, $zero, n
            dirs.add(w & 0xFFFF)
    return {(i, j) for i in dirs for j in range(sizes[i])}


def allow_no_save(out, rom, sym):
    """Play without saving if there is no 16 Kbit EEPROM.

    The game looks for the chip once and hangs on purpose, in one of two empty
    loops, if it is missing or smaller. Both now leave with the error code that
    makes the rest of the game work without a chip. The prototype does so already.
    """
    at = sym["eeprom_init_handler"] - MAIN_DELTA
    end = sym["eeprom_init"] - MAIN_DELTA
    words = dict(zip(range(at, end, 4), struct.unpack_from(">%dI" % ((end - at) // 4), rom.data, at)))
    leave = next(w for o, w in words.items()         # the exit with error 2
                 if w >> 26 == 2 and words.get(o + 4) == 0x24020002)
    loops = [o for o, w in words.items() if w == 2 << 26 | (o + MAIN_DELTA & 0x0FFFFFFF) >> 2]
    if len(loops) != (0 if rom.version == "proto" else 2):
        raise ValueError("save chip check not found")
    for o in loops:
        struct.pack_into(">2I", out, o, leave, 0x24020001)        # li v0, 1


def overlay_names(rom):
    with open(ROOT / "config" / "overlays.csv", newline="") as f:
        return {int(r[rom.version + "_index"]): r["name"] for r in csv.DictReader(f)
                if r[rom.version + "_index"].strip()}


def choose(rom, text):
    all_games = games(rom)
    if text == "all":
        return list(all_games.values())
    if text.isdigit():
        return [all_games[int(text)]] if int(text) in all_games else []
    want = re.sub(r"[^a-z0-9]", "", text.lower().replace("&", "and"))
    keys = {g: g.slug.replace("-", "") for g in all_games.values()}
    exact = [g for g, k in keys.items() if k == want]
    return exact or [g for g, k in keys.items() if want and want in k]


def cast(text):
    out = []
    for name in text.lower().split(","):
        if name not in CHARACTERS or CHARACTERS.index(name) in out:
            raise argparse.ArgumentTypeError("four different names from: " + ", ".join(CHARACTERS))
        out.append(CHARACTERS.index(name))
    if len(out) != 4:
        raise argparse.ArgumentTypeError("needs four names")
    return tuple(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("game", nargs="?", help="number or name from --list, or all")
    ap.add_argument("--list", action="store_true", help="list the mini-games and stop")
    ap.add_argument("-o", "--output", type=Path, help="file to write, or directory for all")
    ap.add_argument("--characters", type=cast, default=(0, 1, 2, 3), metavar="A,B,C,D",
                    help="characters of players 1 to 4 (default mario,luigi,peach,yoshi)")
    ap.add_argument("--difficulty", type=int, choices=range(4), default=0,
                    help="skill of the computer players, 0 (default) to 3")
    ap.add_argument("--skip-explanation", action="store_true", help="start with the mini-game itself")
    ap.add_argument("--endless", action="store_true",
                    help="Puzzle Party Pro only: no time limit, play until the board is full")
    ap.add_argument("--all-files", action="store_true",
                    help="keep every file of the main archive, not only the ones the mini-game needs")
    args = ap.parse_args()
    rom = Rom(args.rom)
    if args.list or not args.game:
        for g in games(rom).values():
            print("%3d  %-28s %s" % (g.number, g.slug, KINDS[g.kind]))
        return
    chosen = choose(rom, args.game)
    if not chosen or len(chosen) > 1 and args.game != "all":
        sys.exit("no mini-game called %r" % args.game if not chosen else
                 "%r fits several: %s" % (args.game, ", ".join(g.slug for g in chosen)))
    if args.endless and args.game != "all" and chosen[0].number != COUNT:
        sys.exit("--endless is for Mario's Puzzle Party Pro")
    folder = ROOT / "build" / rom.version / "minigames"
    if args.game == "all" and args.output:
        folder = args.output
    for g in chosen:
        path = folder / ("%02d-%s.z64" % (g.number, g.slug))
        if args.output and args.game != "all":
            path = args.output
        keep = None if args.all_files else needed_files(rom, g)
        out = build(rom, g, args.characters, args.difficulty, not args.skip_explanation, keep,
                    endless=args.endless)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(out)
        print("%s  %d MB" % (path, len(out) >> 20))


if __name__ == "__main__":
    main()
