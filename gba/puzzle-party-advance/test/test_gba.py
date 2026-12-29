#!/usr/bin/env python3
"""Plays the finished cartridge in mGBA and checks it against HARDWARE.md.

    test_gba.py            every test, side by side
    test_gba.py records    one of them
"""
import os
import random
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import bot
from gba import HERE, Gba

sys.path.insert(0, str(HERE.parent))
import make_cartridge                                               # noqa: E402

FAST, SAFE = 0x4317, 0x0003
WAITCNT, SRAM = 0x04000204, 0x0E000000
MODE_KEY = {1: "LEFT", 2: "RIGHT"}          # from Endless on the title screen
BUILD, FAILING, NO_MENU = "build", "build-fail", "build-no-menu"


def temp(name="save.sav", data=None):
    p = Path(tempfile.mkdtemp()) / name
    if data is not None:
        p.write_bytes(data)
    return p


def bright(g):
    return g.picture().mean() > 40


def begin(g):
    g.run(60)
    assert bright(g), "no title screen"
    g.tap("START")
    g.run(45)
    assert bot.read(g).phase != bot.OVER and bright(g), "the game did not start"


def lose(g, score=None):
    """Fills the board, so that the next piece finds no room. Returns the score."""
    if score is not None:
        bot.poke(g, "score", score)
        bot.poke(g, "level", score // 100 + 1)
    a = g.sym["game"]
    for c in range(1, 5):
        for r in range(1, 19):           # nine garbage blocks per column
            g.w8(a + 40 * c + r, 2 - r % 2)
            g.w8(a + bot.offset["color"] + 40 * c + r, 6)
    for _ in range(60):
        g.tap("UP")
        g.run(6)
        s = bot.read(g)
        if s.phase == bot.OVER:
            assert s.lost
            g.run(50 + 60)
            return s.score
    raise AssertionError("the game went on with a full board")


def table(g, mode=0):
    a = g.sym["save"] + 40 * mode
    return [(g.r32(a + 8 * i), g.r8(a + 8 * i + 4)) for i in range(5)]


def full_speed(g, frames):
    """Every video frame must be used: two of them make one tick."""
    t = bot.offset["ticks"] + g.sym["game"]
    a = g.r32(t)
    g.run(frames)
    return g.r32(t) - a == frames // 2


def test_header():
    for b in (BUILD, FAILING, NO_MENU):
        make_cartridge.check((HERE.parent / b / "puzzle-party-advance.gba").read_bytes())
    nm = Gba(BUILD).sym
    return "header right, one save marker, IWRAM ends at %08X" % nm["__bss_end"]


def test_timing():
    out = []
    for build, keys, want in ((BUILD, (), FAST), (BUILD, ("SELECT",), SAFE), (FAILING, (), SAFE)):
        g = Gba(build, temp())
        g.run(10, *keys)
        begin(g)
        got = g.r16(WAITCNT) & 0x7FFF
        assert got == want, "WAITCNT %04X" % got
        assert full_speed(g, 200), "slow with WAITCNT %04X" % got
        out.append("%04X" % got)
    return "normal %s, Select held %s, cart that fails the test %s; all at full speed" % tuple(out)


def test_records():
    sav = temp()
    g = Gba(BUILD, sav)
    begin(g)
    want = []
    for score in (120, 45, 300, 7, 80, 60, 200):
        want.append(lose(g, score))
        g.tap("A")
        g.run(80)
        top = [s for s, _ in table(g)]
        good = sorted((x for x in want if x), reverse=True)[:5]
        assert top == good + [0] * (5 - len(good)), "%s, not %s" % (top, good)
        g.tap("DOWN")
        g.tap("START")
        g.run(45)
    before = table(g)
    assert len({f for _, f in before}) > 2, "characters are not kept"
    g.close()
    g = Gba(BUILD, sav)
    g.run(60)
    assert table(g) == before, "lost at power-off: %s" % table(g)
    return "sorted, best five kept, back after power-off: %s" % [s for s, _ in before]


def test_timed():
    g = Gba(BUILD, temp())
    g.run(60)
    g.tap(MODE_KEY[1])
    begin(g)
    assert bot.read(g).mode == 1
    lose(g, 50)
    assert table(g, 1)[0][0] == 0, "a lost round was counted"
    g.tap("A")
    g.run(90)
    g.tap("START")
    g.run(45)
    t0 = g.r32("vblanks")
    while bot.turn(g):
        pass
    s = bot.read(g)
    seconds = (g.r32("vblanks") - t0 + 45) / 59.7275
    assert s.time == 0 and not s.lost, "time %d lost %d" % (s.time, s.lost)
    assert 179 < seconds < 183, "%.1f seconds" % seconds
    g.run(120)
    assert table(g, 1)[0][0] == s.score > 0 and table(g, 0)[0][0] == 0
    return "a round takes %.0f s, %d points recorded in its own list; a lost round is not" % (
        seconds, s.score)


def test_quit():
    out = []
    for mode in range(3):
        g = Gba(BUILD, temp())
        g.run(60)
        if mode:
            g.tap(MODE_KEY[mode])
        begin(g)
        bot.poke(g, "score", 33)
        g.tap("START")
        g.run(30)
        a = bot.read(g).ticks
        g.run(100)
        assert bot.read(g).ticks == a, "time goes on during the pause"
        g.tap("START")
        g.run(20)
        assert bot.read(g).ticks > a
        g.tap("START")
        g.run(10)
        g.tap("DOWN")
        g.tap("A")
        g.run(60)
        out.append(table(g, mode)[0][0])
    assert out == [33, 0, 33], out
    return "pause stops the clock; quitting counts in the endless modes only"


def test_bad_saves():
    r = random.Random(3)
    sav = temp()
    g = Gba(BUILD, sav)
    begin(g)
    best = lose(g, 77)
    g.run(30)
    g.close()
    good = sav.read_bytes()
    assert good[0] == 0x50, "nothing in the save file"
    broken = bytearray(good)
    broken[6:20] = bytes(14)
    both = bytearray(broken)
    both[128 + 9] ^= 0x40
    cases = dict(zeros=(bytes(32768), 0), ff=(b"\xff" * 32768, 0),
                 noise=(bytes(r.randrange(256) for _ in range(32768)), 0),
                 half_written=(bytes(broken), best), both_broken=(bytes(both), 0))
    for name, (data, want) in cases.items():
        g = Gba(BUILD, temp(data=data))
        begin(g)
        got = table(g)[0][0]
        assert got == want, "%s: best %d" % (name, got)
    return "empty, 0xFF, random and damaged saves all start; the second copy rescues the first"


def test_old_save():
    """A save of the first version, with two lists instead of three."""
    lists = [[(500, 3), (300, 1), (20, 6), (0, 0), (0, 0)], [(410, 7)] + [(0, 0)] * 4]
    body = bytes([5, 1]) + b"".join(s.to_bytes(3, "little") + bytes([f]) for t in lists for s, f in t)
    n = 0x1234
    for x in body:
        n = (n << 1 & 0xFFFF | n >> 15) ^ x
    copy = (bytes([0x50, 1]) + n.to_bytes(2, "little") + body).ljust(128, b"\xff")
    sav = temp(data=(copy * 2).ljust(32768, b"\xff"))
    for again in range(2):
        g = Gba(BUILD, sav)
        g.run(60)
        assert [table(g, m) for m in (0, 1)] == lists, "round %d" % again
        assert table(g, 2)[0][0] == (77 if again else 0)
        if not again:
            g.tap(MODE_KEY[1])           # it starts on "3 Minutes", the last choice
            begin(g)
            assert bot.read(g).mode == 2
            lose(g, 77)
        g.close()
    return "both old lists are kept, the new one starts empty and is saved beside them"


def test_dirty_start():
    """The menu of a flash cart leaves the hardware in any state."""
    r = random.Random(4)
    g = Gba(BUILD, temp())
    begin(g)                             # sound DMA, timer and interrupts are running
    for a in range(0x03000000, 0x03007E00, 4):
        g.w32(a, r.getrandbits(32))
    for a in list(range(0x05000000, 0x05000400, 4)) + list(range(0x06000000, 0x06018000, 4)) \
            + list(range(0x07000000, 0x07000400, 4)):
        g.w32(a, r.getrandbits(32))
    for a, v in ((0x00, 0xFF45), (0x10, 0x123), (0x40, 0xF00F), (0x48, 0x3F), (0x4C, 0xFFFF),
                 (0x50, 0x3FFF), (0x54, 9), (0x100, 0xC0FF00), (0x104, 0xC4FFF0), (0x204, 0x4317),
                 (0xC4, 0)):
        g.w32(0x04000000 + a, v)
    g.lib.gba_restart_dirty.argtypes = [__import__("ctypes").c_void_p]
    g.lib.gba_restart_dirty(g.core)
    g.run(60)
    fresh = Gba(BUILD, temp())
    fresh.run(60)
    # the panel with the records and the logo do not move
    a, b = g.picture()[:140, 8:140], fresh.picture()[:140, 8:140]
    assert np.abs(a.astype(int) - b).max() <= 8, "the picture differs from a clean start"
    begin(g)
    assert full_speed(g, 200)
    return "same picture and speed as a clean start, from trashed memory and registers"


def test_sound():
    gen = HERE.parent / "build/gen"
    h = (gen / "assets.h").read_text()
    size = {n: int(h.split("#define %s " % n)[1].split()[0])
            for n in ("SONG_PUZZLE_FRAMES", "SONG_PUZZLE_LOOP", "SONG_TITLE_FRAMES")}
    song = np.fromfile(gen / "song_puzzle.bin", np.int8)[:size["SONG_PUZZLE_FRAMES"] * 304]
    g = Gba(BUILD, temp())
    title = g.audio(300)
    assert np.abs(title).mean() > 100, "silent title"
    begin(g)
    at = g.sym["music"] + 12
    while g.r32(at) < size["SONG_PUZZLE_FRAMES"] - 60:
        bot.poke(g, "phase", bot.DEAL)   # nothing happens, so no effects sound
        bot.poke(g, "count", 9)
        g.run(4)
    first = g.r32(at)
    parts = []
    for _ in range(40):
        bot.poke(g, "phase", bot.DEAL)
        bot.poke(g, "count", 9)
        parts.append(g.audio(3))
    got = np.concatenate(parts)[:, 0].astype(float)
    want = np.concatenate([song[first * 304:], song[size["SONG_PUZZLE_LOOP"] * 304:]]).astype(float)
    want = np.interp(np.arange(0, len(got) + 4000) * 18157.16 / 32768, np.arange(len(want)), want)
    # the recording must be the song itself, before the loop as well as after it
    match = []
    for a in range(0, len(got) - 8192, 8192):
        x = got[a:a + 8192] - got[a:a + 8192].mean()
        c = [np.corrcoef(x, want[a + k:a + k + 8192])[0, 1] for k in range(0, 1500)
             if a + k + 8192 <= len(want)]
        match.append(max(c))
    best = min(match)
    assert best > 0.95, "correlations %s across the loop" % np.round(match, 3)
    g = Gba(BUILD, temp())
    begin(g)
    g.run(20)
    g.tap("UP")
    left = 0
    for _ in range(40):
        g.run(1)
        left = max(left, g.r32(g.sym["effect"]))
    assert left > 5, "no effect played"
    return "music right across its loop (correlation %.3f), effects play" % best


def test_stack():
    g = Gba(BUILD, temp())
    g.run(20)
    bottom = (g.sym["__bss_end"] + 3) & ~3
    top = 0x03007D00
    for a in range(bottom, top, 4):
        g.w32(a, 0xDEADBEEF)
    begin(g)
    for _ in range(60):
        bot.turn(g)
    lose(g)
    g.tap("A")
    g.run(100)
    used = next(a for a in range(bottom, 0x03007F00, 4) if g.r32(a) & 0xFFFFFFFF != 0xDEADBEEF)
    assert used > 0x03007500, "the stack reaches down to %08X" % used
    return "deepest stack %d bytes, %d KB of IWRAM never used" % (
        0x03007F00 - used, (used - bottom) // 1024)


def test_random_keys():
    names = "A B SELECT START RIGHT LEFT UP DOWN R L".split()
    frames = restarts = 0
    for seed in range(6):
        r = random.Random(seed)
        g = Gba(BUILD, temp())
        g.run(30)
        for _ in range(2500):
            n = r.randrange(1, 9)
            keys = [k for k in names if r.random() < 0.15]
            before = g.r32("vblanks")
            g.run(n, *keys)
            frames += n
            now = g.r32("vblanks")
            if now < before:             # "Return to menu" starts the game anew in mGBA
                restarts += 1
                g.run(30)
                continue
            assert n - 2 <= now - before <= n + 1, "stopped, seed %d" % seed
        assert 0 <= bot.read(g).phase <= bot.OVER and g.picture().std() > 5
        for mode in range(3):
            top = [s for s, _ in table(g, mode)]
            assert top == sorted(top, reverse=True) and all(0 <= s <= 99999 for s in top)
    return "%d frames of random keys, nothing stopped, %d restarts from the menu" % (frames, restarts)


def test_no_menu():
    """The build without "Return to menu": two lines, and nothing in it that could leave."""
    g = Gba(NO_MENU, temp())
    assert "exit_to_loader" not in g.sym
    begin(g)
    bot.poke(g, "score", 55)
    for keys, over in ((("DOWN", "DOWN"), False), (("UP",), True)):
        a = bot.read(g).ticks
        g.tap("START")
        g.run(10)
        for k in keys:
            g.tap(k)
        g.tap("A")
        g.run(60)
        assert (table(g)[0][0] == 55) == over and (bot.read(g).ticks > a or over)
    return "two lines in the pause menu, both work"


def test_full_screens():
    """The longest texts and the most objects, on both screens."""
    g = Gba(BUILD, temp())
    g.run(60)
    a = g.sym["save"]
    for i in range(15):
        g.w32(a + 8 * i, 99999)
        g.w8(a + 8 * i + 4, 6)
    g.tap("UP")
    g.run(20)
    out = [g.late(200)]
    begin(g)

    def crowd():
        a = g.sym["game"]
        for c in range(1, 5):
            for r in range(1, 17):
                g.w8(a + 40 * c + r, 2 - r % 2)
        bot.poke(g, "phase", bot.DEAL)
        bot.poke(g, "count", 9)
        bot.poke(g, "score", 99999)
        g.w32("chain_shown", 9)
        g.w32("chain_left", 60)
    out.append(g.late(200, crowd))
    assert max(out) <= 5, "pictures late: %d on the title, %d in the game" % tuple(out)
    return "%d and %d of 200 pictures late" % tuple(out)


def test_loader():
    """The way back to the menu of an EZ-Flash, with a pretended cartridge: the page
    write replaces the whole ROM, as on the real one, by a small program."""
    out = []
    for mode in (0, 1):
        sav = temp()
        g = Gba(BUILD, sav)
        g.lib.gba_fake_loader.argtypes = [__import__("ctypes").c_void_p]
        g.lib.gba_fake_loader(g.core)
        g.run(60)
        if mode:
            g.tap(MODE_KEY[mode])
        begin(g)
        bot.poke(g, "score", 44)
        g.tap("START")
        g.run(10)
        g.tap("UP")                      # from the first line to the last
        g.tap("A")
        g.run(60)
        assert g.r32(0x02000000) == 0x600DCAFE, "the menu did not start"
        state = [g.r32(0x02000000 + 4 * i) & 0xFFFFFFFF for i in range(1, 8)]
        assert state[0] & 1 == 0 and not any(state[2:6]), "left running: %s" % state
        assert state[1] & 0xFFFF == 0, "cartridge timing %X" % state[1]
        g.close()
        g = Gba(BUILD, sav)
        g.run(60)
        out.append(table(g, mode)[0][0])
    assert out == [44, 0], out
    return "the menu starts, with interrupts, DMA and sound off; the score is saved first"


TESTS = {n[5:]: f for n, f in list(globals().items()) if n.startswith("test_")}


def one(name):
    t = time.time()
    try:
        return name, True, TESTS[name](), time.time() - t
    except Exception as e:                                          # noqa: BLE001
        import traceback
        return name, False, "%s\n%s" % (e, traceback.format_exc()), time.time() - t


def main():
    names = sys.argv[1:] or list(TESTS)
    Gba(BUILD).close()                   # compiles the shim once
    with Pool(min(len(names), max(1, (os.cpu_count() or 2) - 1))) as p:
        bad = 0
        for name, ok, text, s in p.imap_unordered(one, names):
            print("%-4s %-12s %4.0f s  %s" % ("ok" if ok else "BAD", name, s, text), flush=True)
            bad += not ok
    print("%d of %d cartridge tests passed" % (len(names) - bad, len(names)))
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
