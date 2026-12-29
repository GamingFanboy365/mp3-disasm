"""Turns songs and sound effects of the N64 ROM into 8-bit samples for the GBA.

The GBA plays finished recordings, so the N64 player is imitated here, at build
time: notes of the song with the instruments of its bank, and the scripts of the
effects. Reverb is left out.
"""
import math
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from mp3 import audio                                               # noqa: E402

PER_FRAME = 304                          # samples per video frame
RATE = 16777216 / 924                    # 924 CPU cycles per sample, 18157 Hz
FPS = RATE / PER_FRAME
WORK = 2 * RATE                          # rendered at twice the rate, then filtered


def half(x):
    """Low-pass and drop every other sample."""
    n = np.arange(-31, 32)
    k = np.sinc(n * 0.46) * 0.46 * np.hamming(63)
    return np.convolve(x, k / k.sum(), "same")[::2]


def cents(c):
    return 2.0 ** (c / 1200)


class Wave:
    def __init__(self, pcm, loop):
        self.pcm = np.array(pcm + [0, 0], np.float64)
        self.loop = loop if loop and loop[2] else None

    def read(self, pos):
        """Samples at fractional positions, linearly interpolated."""
        pos = np.array(pos)
        if self.loop:
            a, b = self.loop[:2]
            late = pos >= b
            pos[late] = a + (pos[late] - a) % (b - a)
        else:
            pos = np.minimum(pos, len(self.pcm) - 2)
        i = pos.astype(np.int64)
        f = pos - i
        return self.pcm[i] * (1 - f) + self.pcm[np.minimum(i + 1, len(self.pcm) - 1)] * f


def to_bytes(x, frames=None, peak=1.0):
    """Signed 8-bit samples; soft limit instead of clipping."""
    if frames:
        x = np.concatenate([x, np.zeros(max(0, frames * PER_FRAME - len(x)))])[:frames * PER_FRAME]
    y = np.tanh(x * peak) * 126
    return np.round(y).astype(np.int8).tobytes()


# ---- songs ---------------------------------------------------------------------

class Song:
    """data: samples; frames: length; loop: first frame of the loop or None."""

    def __init__(self, rom, index, loudness):
        base = rom.info["mbf0"]
        self.song = audio.songs(rom.data, base)[index]
        self.inst = audio.InstrumentFile(rom.data, base)
        self.bank = self.inst.banks[self.song.bank]
        self.waves = {}
        division, tracks, loops = audio.cseq_events(self.song.data)
        self.tempo = sorted((t, int.from_bytes(m[3:6], "big") / 1e6 / division)
                            for _, _, ev in tracks for t, m in ev if m[0] == 0xFF)
        start = {ti: tk for ti, kind, _, tk, _ in loops if kind == "start"}
        end = {ti: tk for ti, kind, _, tk, _ in loops if kind == "end"}
        first = min(start.values()) if start else None
        length = end[min(start)] - start[min(start)] if start else 0
        last = first + 2 * length if start else max(t for _, t, _ in tracks)
        # The loop has to be a whole number of video frames: stretch a little.
        self.stretch = 1.0
        if start:
            t = (self.seconds(first + length) - self.seconds(first)) * FPS
            self.stretch = round(t) / t
            t0 = self.seconds(first) * FPS
            self.lead = (math.ceil(t0) - t0) / FPS
        else:
            self.lead = 0.0
        tail = 0 if start else 1.0
        self.out = np.zeros(int((self.seconds(last) + self.lead + tail) * WORK) + 8)
        for ti, stop, ev in tracks:
            if start:
                a, b = start[ti], end[ti]
                body = [(t, m) for t, m in ev if t >= a and m[0] != 0xFF]
                ev = ev + [(t + b - a, m) for t, m in body] + [(t + 2 * (b - a), m) for t, m in body]
            self.track(ev, last)
        pcm = half(self.out)
        rms = np.sqrt(np.mean(pcm ** 2))
        frames = round((self.seconds(last) + self.lead + tail) * FPS)
        self.frames = frames
        self.loop = round((self.seconds(first + length) + self.lead) * FPS) if start else None
        self.data = to_bytes(pcm / rms * loudness, frames)
        if start:                        # what the DMA reads ahead after the end
            a = self.loop * PER_FRAME
            self.data += self.data[a:a + 64]
        else:
            self.data += bytes(64)

    def seconds(self, tick):
        s, t0, per = 0.0, 0, 0.5 / 480
        for t, p in self.tempo:
            if t >= tick:
                break
            s, t0, per = s + (t - t0) * per, t, p
        return (s + (tick - t0) * per) * self.stretch

    def wave(self, base):
        if base not in self.waves:
            w = self.inst.waves[base]
            raw = self.inst.tbl[base:base + w["length"]]
            self.waves[base] = Wave(audio.vadpcm_decode(raw, w["book"]), w["loop"])
        return self.waves[base]

    def track(self, events, last):
        program, volume, on = 0, 127, {}
        # note ends come first at the same tick
        for t, m in sorted(events, key=lambda e: (e[0], e[1][0] >> 4 != 8)):
            kind = m[0] >> 4
            if kind == 0xC:
                program = m[1]
            elif kind == 0xB and m[1] == 7:
                volume = m[2]
            elif kind == 9 and t < last:
                on[m[1]] = (t, m[2], program, volume)
            elif kind == 8 and m[1] in on:
                self.note(m[1], *on.pop(m[1]), t)

    def note(self, key, t, velocity, program, volume, stop):
        ins = self.bank["percussion"] if program is None else self.bank["instruments"][program]
        for s in ins["sounds"]:
            if s["keys"][0] <= key <= s["keys"][1] and s["velocity"][0] <= velocity <= s["velocity"][1]:
                break
        else:
            return
        a = int((self.seconds(t) + self.lead) * WORK)
        held = self.seconds(stop) - self.seconds(t)
        att, dec, rel = s["attack"] / 1e6, s["decay"] / 1e6, max(s["release"] / 1e6, 0.004)
        n = min(int((held + rel) * WORK), len(self.out) - a)
        if n <= 0:
            return
        step = 32000 / WORK * cents((key - s["base_key"]) * 100 + s["detune"])
        x = np.arange(n) / WORK
        va, vd = s["attack_volume"] / 127, s["decay_volume"] / 127
        env = np.interp(x, [0, max(att, 1e-4), max(att, 1e-4) + max(dec, 1e-4)], [0 if att else va, va, vd])
        top = np.interp(held, [0, max(att, 1e-4), max(att, 1e-4) + max(dec, 1e-4)], [0 if att else va, va, vd])
        env = np.where(x < held, env, top * np.maximum(0, 1 - (x - held) / rel))
        gain = velocity / 127 * volume / 127 * ins["volume"] / 127 * s["volume"] / 127 / 32768
        self.out[a:a + n] += self.wave(s["wave"]).read(np.arange(n) * step) * env * gain


# ---- effects -------------------------------------------------------------------

# operand bytes of the script commands (docs/formats/audio.md)
OPERANDS = {0x02: 3, 0x03: 4, 0x04: 4, 0x10: 2, 0x12: 2, 0x13: 2, 0x14: 1, 0x15: 1, 0x16: 1,
            0x17: 1, 0x19: 2, 0x1A: 2, 0x1B: 1, 0x20: 4, 0x21: 2, 0x22: 5, 0x23: 3, 0x24: 2,
            0x30: 1, 0x31: 1, 0x32: 4, 0x33: 4, 0x34: 4, 0x35: 2, 0x40: 3, 0x42: 3, 0x44: 5,
            0x50: 1, 0x51: 3, 0x52: 3, 0x58: 1, 0x59: 1, 0x5A: 1}
TICK = 1 / 60


def lfo(kind, rate, tick):
    period = 0x105 - rate
    p = 2 * tick % period / period
    if kind == 1:
        return math.sin(2 * math.pi * p)
    if kind == 2:
        return 4 * p if p < 0.25 else 2 - 4 * p if p < 0.75 else 4 * p - 4
    if kind == 3:
        return 2 * p - 1
    return (1 if p < 0.5 else -1) if kind == 4 else 0.0


class Effects:
    def __init__(self, rom):
        self.bank = audio.SoundBank(rom.data, rom.info["sbf0"])
        self.d, self.base = rom.data, self.bank.base + self.bank.sfx_off
        self.scripts = self.bank.effects()

    def render(self, *numbers):
        """The effects played together, at the output rate."""
        out = np.zeros(int(4 * WORK))
        for n in numbers:
            b = self.scripts[n][1]
            for k in range(b[0]):
                self.layer(out, self.base + struct.unpack_from(">I", b, 12 + 8 * k)[0])
        pcm = half(out)
        loud = np.nonzero(np.abs(pcm) > 0.002)[0]
        return pcm[:loud[-1] + 1] if len(loud) else pcm[:1]

    def layer(self, out, pc):
        d = self.d
        sample = rate = None
        volume, pitch, wait, tick, loops = 127, 0, 0, 0, {}
        wobble = depth = 0
        start = stop = None                      # ticks of key on and off
        curve = []                               # volume and pitch per tick
        ended = False
        while tick < 240 and not (ended and stop is not None):
            while not wait and not ended:
                at, op = pc, d[pc]
                pc += 1
                if not op & 0x80:
                    while True:
                        wait = wait << 7 | d[pc] & 0x7F
                        pc += 1
                        if not d[pc - 1] & 0x80:
                            break
                op &= 0x7F
                arg = d[pc:pc + OPERANDS.get(op, 0)]
                pc += len(arg)
                word = struct.unpack(">h", arg[-2:])[0] if len(arg) > 1 else 0
                if op == 0x00:
                    ended = True
                    stop = tick if stop is None else stop
                elif op == 0x02:
                    left = loops.get(at)
                    if left == 1:
                        del loops[at]
                    else:
                        loops[at] = arg[0] if left is None else left - 1
                        pc = at + word
                elif op == 0x10:
                    pitch, start, curve = word, tick, []
                elif op == 0x11:
                    stop = tick
                elif op in (0x12, 0x13):
                    sample = word & 0x7FFF
                elif op == 0x14:
                    volume = arg[0] & 0x7F
                elif op == 0x15:
                    volume = min(127, max(0, volume + (arg[0] ^ 0x80) - 0x80))
                elif op == 0x19:
                    pitch = word
                elif op == 0x1A:
                    pitch += word
                elif op == 0x20:
                    wobble = arg[0], arg[1]
                elif op == 0x21:
                    depth = word
                elif op == 0x35:
                    rate = word & 0xFFFF
            wait = max(0, wait - 1)
            bend = depth * lfo(*wobble, tick - start) if wobble and start is not None else 0
            curve.append((volume / 127, pitch + bend))
            tick += 1
        if start is None or sample is None:
            return
        s = self.bank.sample(sample)
        w = Wave(audio.vadpcm_decode(self.bank.raw(s), s.book), s.loop)
        hold = (stop if stop is not None else tick) - start
        rel = max(s.release / 1e6, 0.004)
        a, n = int(start * TICK * WORK), int((hold * TICK + rel) * WORK)
        n = min(n, len(out) - a)
        x = np.arange(n) / WORK
        ticks = np.arange(len(curve)) * TICK
        vol = np.interp(x, ticks, [c[0] for c in curve])
        step = (rate or s.rate) / WORK * cents(np.interp(x, ticks, [c[1] for c in curve]))
        pos = np.concatenate([[0], np.cumsum(step)[:-1]])
        if not w.loop:
            vol = np.where(pos < len(w.pcm) - 2, vol, 0)
        vol = vol * np.clip(1 - (x - hold * TICK) / rel, 0, 1)
        out[a:a + n] += w.read(pos) * vol * s.volume / 127 / 32768
