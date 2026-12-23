"""Hudson audio banks: MBF0 (music), SBF0 (samples + effects), FXD0 (reverb).

See docs/formats/audio.md. All offsets are relative to the start of the bank
unless stated otherwise.
"""
import struct
from dataclasses import dataclass

U = struct.unpack_from


# --------------------------------------------------------------------------
# MBF0: libultra compressed-MIDI ("CSeq") songs

@dataclass
class Song:
    index: int
    priority: int
    volume: int
    bank: int                    # instrument bank index in the B1 file
    flags: int
    offset: int
    size: int
    data: bytes


def music_header(d, base):
    """Song count and the {ctl, tbl} (offset, size) trailer after the table."""
    assert d[base:base + 4] == b"MBF0"
    n = U(">I", d, base + 4)[0]
    ctl, ctl_n, tbl, tbl_n = U(">4I", d, base + 0x40 + 16 * n)
    return n, (ctl, ctl_n), (tbl, tbl_n)


def songs(d, base):
    assert d[base:base + 4] == b"MBF0"
    out = []
    for i in range(U(">I", d, base + 4)[0]):
        a, vol, b, c, fl, off, size = U(">4BIII", d, base + 0x40 + 16 * i)
        out.append(Song(i, a, vol, b, fl, off, size, d[base + off:base + off + size]))
    return out


class _Track:
    """Byte reader that expands CSeq back-references."""

    def __init__(self, b, pos):
        self.b, self.pos = b, pos
        self.ref, self.left = 0, 0

    def byte(self):
        if self.left:
            v = self.b[self.ref]
            self.ref += 1
            self.left -= 1
            return v
        v = self.b[self.pos]
        self.pos += 1
        if v != 0xFE:
            return v
        hi = self.b[self.pos]
        self.pos += 1
        if hi == 0xFE:                          # escaped literal FE
            return 0xFE
        lo, n = self.b[self.pos], self.b[self.pos + 1]
        self.pos += 2
        self.ref = self.pos - 4 - (hi << 8 | lo)
        self.left = n
        return self.byte()

    def varlen(self):
        v = 0
        while True:
            c = self.byte()
            v = v << 7 | c & 0x7F
            if not c & 0x80:
                return v


def _varlen(v):
    out = [v & 0x7F]
    while v := v >> 7:
        out.append(v & 0x7F | 0x80)
    return bytes(reversed(out))


def cseq_events(b):
    """Decode every track to [(tick, midi bytes)], plus the division and loops.

    Loop markers are returned separately because plain MIDI cannot express
    them: (track, kind, loop id, tick, count)."""
    offs = U(">16I", b)
    division = U(">I", b, 64)[0]
    tracks, loops = [], []
    for ti, off in enumerate(offs):
        if not off:
            continue
        t = _Track(b, off)
        tick, status, ev = 0, 0, []
        while True:
            tick += t.varlen()
            c = t.byte()
            if c == 0xFF:
                kind = t.byte()
                if kind == 0x51:
                    ev.append((tick, bytes([0xFF, 0x51, 3, t.byte(), t.byte(), t.byte()])))
                elif kind == 0x2F:
                    break
                elif kind == 0x2E:
                    loops.append((ti, "start", t.byte(), tick, None))
                    t.byte()
                elif kind == 0x2D:
                    # Loop end reads its operands without back-reference expansion.
                    count, _cur = t.b[t.pos], t.b[t.pos + 1]
                    t.pos += 6
                    loops.append((ti, "end", None, tick, count))
                else:
                    raise ValueError("track %d: meta FF %02X" % (ti, kind))
                continue
            if c & 0x80:
                status, d1 = c, t.byte()
            else:
                d1 = c
            hi = status & 0xF0
            if hi == 0x90:
                vel, dur = t.byte(), t.varlen()
                ev.append((tick, bytes([status, d1, vel])))
                ev.append((tick + dur, bytes([status & 0x0F | 0x80, d1, 0])))
            elif hi in (0xC0, 0xD0):
                ev.append((tick, bytes([status, d1])))
            elif hi in (0x80, 0xA0, 0xB0, 0xE0):
                ev.append((tick, bytes([status, d1, t.byte()])))
            else:
                raise ValueError("track %d: status %02X" % (ti, status))
        tracks.append((ti, tick, ev))
    return division, tracks, loops


def to_midi(b):
    """Convert one CSeq song to a type-1 Standard MIDI File (loops unrolled 1x)."""
    division, tracks, loops = cseq_events(b)
    out = [b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), division)]
    for ti, end, ev in tracks:
        ev = ev + [(tk, b"\xFF\x06" + bytes([len(n)]) + n) for t, k, _, tk, _c in loops
                   if t == ti for n in [b"loopStart" if k == "start" else b"loopEnd"]]
        body, last = b"", 0
        for tk, msg in sorted(ev, key=lambda e: (e[0], e[1][0] & 0xF0 != 0x80)):
            body += _varlen(tk - last) + msg
            last = tk
        body += _varlen(max(end - last, 0)) + b"\xFF\x2F\x00"
        out.append(b"MTrk" + struct.pack(">I", len(body)) + body)
    return b"".join(out)


class InstrumentFile:
    """libultra ALBankFile ("B1"): banks > instruments > sounds > ADPCM waves.

    Offsets in the control file are relative to its start."""

    def __init__(self, d, base):
        _, (c, cn), (t, tn) = music_header(d, base)
        self.ctl, self.tbl = d[base + c:base + c + cn], d[base + t:base + t + tn]
        magic, n = U(">2sH", self.ctl)
        assert magic == b"B1"
        self.waves = {}
        self.banks = [self._bank(o) for o in U(">%dI" % n, self.ctl, 4)]

    def _bank(self, o):
        n, _fl, rate, perc = U(">HHII", self.ctl, o)
        inst = U(">%dI" % n, self.ctl, o + 12)
        return dict(rate=rate, percussion=self._instrument(perc) if perc else None,
                    instruments=[self._instrument(i) if i else None for i in inst])

    def _instrument(self, o):
        f = U(">12BhH", self.ctl, o)
        names = ("volume", "pan", "priority", "flags", "trem_type", "trem_rate",
                 "trem_depth", "trem_delay", "vib_type", "vib_rate", "vib_depth",
                 "vib_delay", "bend_range")
        r = dict(zip(names, f))
        r["sounds"] = [self._sound(s) for s in U(">%dI" % f[13], self.ctl, o + 16)]
        return r

    def _sound(self, o):
        env, key, wav, pan, vol = U(">IIIBB", self.ctl, o)
        att, dec, rel, av, dv = U(">3I2B", self.ctl, env)
        vmin, vmax, kmin, kmax, kbase, detune = U(">5Bb", self.ctl, key)
        base, length, kind, _fl, loop, book = U(">IIBBxxII", self.ctl, wav)
        if kind != 0:
            raise ValueError("music wave %X is not ADPCM" % wav)
        self.waves[base] = dict(length=length, book=_book(self.ctl, book),
                                loop=U(">3I", self.ctl, loop) if loop else None)
        return dict(wave=base, pan=pan, volume=vol, attack=att, decay=dec, release=rel,
                    attack_volume=av, decay_volume=dv, velocity=[vmin, vmax],
                    keys=[kmin, kmax], base_key=kbase, detune=detune)


def _book(b, off):
    order, npred = U(">2I", b, off)
    if order != 2:
        raise ValueError("ADPCM order %d" % order)
    rows = [U(">8h", b, off + 8 + 16 * k) for k in range(2 * npred)]
    return tuple(zip(rows[::2], rows[1::2]))


# --------------------------------------------------------------------------
# SBF0: VADPCM samples, effect scripts, envelope tables

@dataclass
class Sample:
    index: int
    rate: int
    pan: int
    volume: int
    attack: int                  # envelope times in microseconds
    decay: int
    release: int
    offset: int                  # into the wave data block
    length: int
    loop: tuple                  # (start, end, count) in samples, or None
    book: tuple                  # ((order-2 row, order-1 row), ...) of 8 ints


class SoundBank:
    def __init__(self, d, base):
        assert d[base:base + 4] == b"SBF0"
        self.d, self.base = d, base
        (_, self.n_samples, self.ptr_off, self.ptr_size, _, self.wave_off, self.wave_size,
         self.n_sfx, self.sfx_off, self.sfx_size,
         self.n_curves, self.curve_off, self.curve_size) = U(">13I", d, base + 0x40)

    def sample(self, i):
        d, t = self.d, self.base + self.ptr_off
        env, rate, wav, pan, vol = U(">IIIBB", d, t + 16 * i)
        att, dec, rel = U(">3I", d, t + env)
        off, length, kind, _fl, loop, book = U(">IIBBxxII", d, t + wav)
        if kind != 0:
            raise ValueError("sample %d is not ADPCM" % i)
        lp = U(">3I", d, t + loop) if loop else None
        return Sample(i, rate, pan, vol, att, dec, rel, off, length, lp,
                      _book(d, t + book))

    def raw(self, s):
        o = self.base + self.wave_off + s.offset
        return self.d[o:o + s.length]

    def _split(self, off, n, size):
        t = self.base + off
        o = U(">%dI" % n, self.d, t)
        end = sorted(set(o)) + [size]
        nxt = dict(zip(end, end[1:]))
        return [(x, self.d[t + x:t + nxt[x]]) for x in o]

    def effects(self):
        return self._split(self.sfx_off, self.n_sfx, self.sfx_size)

    def curves(self):
        return self._split(self.curve_off, self.n_curves, self.curve_size)


def vadpcm_decode(raw, book):
    """N64 VADPCM: 9 byte frames (scale/predictor header + 16 nibbles)."""
    out = []
    push = out.append
    l1 = l2 = 0                                  # previous, one before previous
    for p in range(0, len(raw) - 8, 9):
        head = raw[p]
        scale = head >> 4
        b2, b1 = book[head & 15]
        nib = []
        for c in raw[p + 1:p + 9]:
            nib.append(c >> 4)
            nib.append(c & 15)
        for half in (nib[:8], nib[8:]):
            e = [(x - 16 if x > 7 else x) << scale for x in half]
            for i in range(8):
                acc = b2[i] * l2 + b1[i] * l1 + (e[i] << 11)
                for j in range(i):
                    acc += b1[i - 1 - j] * e[j]
                v = acc >> 11
                push(-32768 if v < -32768 else 32767 if v > 32767 else v)
            l1, l2 = out[-1], out[-2]
    return out


# --------------------------------------------------------------------------
# FXD0: libultra AL_FX_CUSTOM parameter blocks

FX_FIELDS = ("input", "output", "fbcoef", "ffcoef", "gain",
             "chorus_rate", "chorus_depth", "lowpass")


def effects_params(d, base):
    assert d[base:base + 4] == b"FXD0"
    n = U(">I", d, base + 4)[0]
    out, p = [], base + 16
    for _ in range(n):
        sections, length = U(">2I", d, p)
        out.append(dict(length=length, sections=[
            dict(zip(FX_FIELDS, U(">8i", d, p + 8 + 32 * k))) for k in range(sections)]))
        p += FX_STRIDE
    return out


FX_STRIDE = 0x208                               # room for 16 sections
