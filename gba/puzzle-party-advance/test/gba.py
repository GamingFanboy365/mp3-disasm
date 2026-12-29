"""Drives the game in libmgba, without a window."""
import ctypes as C
import re
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KEYS = {k: 1 << i for i, k in enumerate("A B SELECT START RIGHT LEFT UP DOWN R L".split())}


def library():
    so = HERE.parent / "build/test/shim.so"
    src = HERE / "mgba_shim.c"
    if not so.exists() or so.stat().st_mtime < src.stat().st_mtime:
        so.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["gcc", "-shared", "-fPIC", "-O1", "-o", so, src, "-lmgba"], check=True)
    lib = C.CDLL(str(so))
    lib.gba_open.restype = C.c_void_p
    lib.gba_video.restype = C.POINTER(C.c_uint32)
    for n in ("gba_r32", "gba_r16", "gba_r8"):
        getattr(lib, n).restype = C.c_uint32
        getattr(lib, n).argtypes = [C.c_void_p, C.c_uint32]
    lib.gba_w32.argtypes = lib.gba_w8.argtypes = [C.c_void_p, C.c_uint32, C.c_uint32]
    lib.gba_pc.restype = C.c_uint32
    lib.gba_pc.argtypes = [C.c_void_p]
    lib.gba_run.argtypes = [C.c_void_p, C.c_int, C.c_int]
    lib.gba_open.argtypes = [C.c_char_p, C.c_char_p]
    lib.gba_close.argtypes = [C.c_void_p]
    lib.gba_audio.argtypes = [C.c_void_p, C.c_void_p, C.c_int]
    lib.gba_audio_rate.argtypes = [C.c_void_p, C.c_double]
    return lib


class Gba:
    def __init__(self, build, sav=None):
        self.lib = library()
        rom = HERE.parent / build / "puzzle-party-advance.gba"
        self.core = self.lib.gba_open(str(rom).encode(), str(sav).encode() if sav else None)
        assert self.core, "mGBA did not load " + str(rom)
        nm = subprocess.run(["arm-none-eabi-nm", rom.with_suffix(".elf")], capture_output=True,
                            text=True, check=True).stdout
        self.sym = {n: int(a, 16) for a, n in re.findall(r"^(\w+) \w (\S+)$", nm, re.M)}

    def run(self, frames=1, *keys):
        self.lib.gba_run(self.core, frames, sum(KEYS[k] for k in keys))

    def late(self, frames, step=lambda: None):
        """How many pictures were not ready in time: the CPU was not yet waiting."""
        n = 0
        for _ in range(frames):
            step()
            self.run(1)
            n += self.lib.gba_pc(self.core) > 0x4000
        return n

    def tap(self, *keys, hold=3, wait=3):
        self.run(hold, *keys)
        self.run(wait)

    def r32(self, a):
        v = self.lib.gba_r32(self.core, self.at(a))
        return v - (v >> 31 << 32)

    def r16(self, a):
        return self.lib.gba_r16(self.core, self.at(a))

    def r8(self, a):
        return self.lib.gba_r8(self.core, self.at(a))

    def w32(self, a, v):
        self.lib.gba_w32(self.core, self.at(a), v & 0xFFFFFFFF)

    def w8(self, a, v):
        self.lib.gba_w8(self.core, self.at(a), v)

    def at(self, a):
        return self.sym[a] if isinstance(a, str) else a

    def picture(self):
        v = np.ctypeslib.as_array(self.lib.gba_video(), (160, 240)).copy()
        return np.stack([v & 255, v >> 8 & 255, v >> 16 & 255], -1).astype(np.uint8)

    def audio(self, frames, *keys):
        """Runs and returns the sound as (n, 2) samples at 32768 Hz."""
        buf = (C.c_int16 * 8192)()
        self.lib.gba_audio_rate(self.core, 32768.0)
        self.lib.gba_audio(self.core, buf, 4096)
        parts = []
        for _ in range(frames):
            self.run(1, *keys)
            n = self.lib.gba_audio(self.core, buf, 4096)
            parts.append(np.array(buf[:2 * n], np.int16).reshape(-1, 2))
        return np.concatenate(parts)

    def close(self):
        self.lib.gba_close(self.core)
