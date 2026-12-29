"""Plays the game by reading its board from memory: a tester, not a master."""
import ctypes as C

COLS, ROWS = 4, 40


class Faller(C.Structure):
    _fields_ = [("color", C.c_int8), ("col", C.c_int8), ("squashed", C.c_uint8), ("landed", C.c_uint8),
                ("y", C.c_int16), ("old_y", C.c_int16), ("target", C.c_int16),
                ("speed", C.c_uint8), ("loud", C.c_uint8)]


class Gone(C.Structure):
    _fields_ = [(n, C.c_uint8) for n in ("col", "row", "color")]


INTS = "phase count after_fall chain chain_gain cleared level score mode time ticks lost"


class Game(C.Structure):
    """Game of rules.h."""
    _fields_ = [("state", C.c_uint8 * ROWS * (COLS + 2)), ("color", C.c_int8 * ROWS * (COLS + 2)),
                ("fallers", Faller * 96), ("n_fallers", C.c_int32),
                ("piece", C.c_int8 * 2), ("next", C.c_int8 * 2)] + \
               [(n, C.c_int32) for n in ("x old_x goal_x dir y old_y dropping grounded squash "
                                         "crush_a crush_b thwomp_again " + INTS).split()] + \
               [("seed", C.c_uint32), ("events", C.c_uint32), ("gone", Gone * 80), ("n_gone", C.c_int32)]


DEAL, PIECE, THWOMP, CRUSH, FALL, OVER = range(6)
offset = {n: getattr(Game, n).offset for n, *_ in Game._fields_}


def read(gba):
    base = gba.sym["game"]
    raw = bytearray()
    for a in range(0, (offset["fallers"] + 3) // 4 * 4, 4):
        raw += gba.lib.gba_r32(gba.core, base + a).to_bytes(4, "little")
    g = Game.from_buffer(raw + bytearray(C.sizeof(Game)))
    for n in ("piece", "next"):
        for i in range(2):
            v = gba.r8(base + offset[n] + i)
            getattr(g, n)[i] = v - (v >> 7 << 8)
    for n in ["x", "dir", "y"] + INTS.split():
        setattr(g, n, gba.r32(base + offset[n]))
    return g


def poke(gba, name, value):
    gba.w32(gba.sym["game"] + offset[name], value)


def choose(g):
    """(column 1-4, turned round?) that touches the most of its own colours."""
    tops = [0] + [next(r for r in range(1, ROWS) if g.state[c][r] == 0) for c in range(1, 5)]
    if g.piece[0] == 7:
        return max(range(1, 4), key=lambda c: tops[c] + tops[c + 1]), False
    best = None
    for c in range(1, 5):
        for turned in (False, True):
            low, high = (g.piece[1], g.piece[0]) if turned else (g.piece[0], g.piece[1])
            r = tops[c]
            if r + 3 > 20:
                continue
            value = -0.35 * r
            value += 6 * (g.color[c][r - 1] == low)
            for i in range(4):
                k = low if i < 2 else high
                value += 3 * (g.color[c - 1][r + i] == k) + 3 * (g.color[c + 1][r + i] == k)
            if best is None or value > best[0]:
                best = value, c, turned
    return best[1:] if best else (1, False)


def turn(gba, on_frame=None, drop=True):
    """Plays one piece. Returns the game state after it, or None when it is over."""
    def run(n, *keys):
        for _ in range(n):
            gba.run(1, *keys)
            if on_frame:
                on_frame(gba)

    for _ in range(600):
        g = read(gba)
        if g.phase in (PIECE, THWOMP, OVER):
            break
        run(1)
    if g.phase == OVER:
        return None
    col, turned = choose(g)
    if turned:
        run(3, "A")
        run(3)
    for _ in range(8):
        g = read(gba)
        if g.phase not in (PIECE, THWOMP) or g.x // 14 + 1 == col:
            break
        run(3, "RIGHT" if g.x // 14 + 1 < col else "LEFT")
        run(9)
    if drop and g.phase in (PIECE, THWOMP):
        run(3, "UP")
        run(3)
    return g
