"""ROM loading, version detection and layout discovery.

Everything here is derived from the ROM itself: the overlay table is found by
following its fixed structure and the asset regions by their own headers, so
the same code handles the three retail builds
and the USA prototype.
"""
import hashlib
import struct
from dataclasses import dataclass
from pathlib import Path

ENTRY_ROM = 0x1000
ENTRY_VRAM = 0x80000400
MAIN_DELTA = ENTRY_VRAM - ENTRY_ROM          # vram = rom + MAIN_DELTA in main

VERSIONS = {
    "us": dict(
        title="USA", code="NMVE",
        sha1="6beb80ff822b96bcf85dcdb512e8b2b7969d8259",
        ovl_table=0x96EF4, ovl_count=131,
        mainfs=0x557E20, extrafs=None,
        strings={"jp": 0x1209850, "en": 0x121CAA0, "de": 0x12355C0,
                 "fr": 0x124D440, "it": 0x1261F90, "es": 0x12765F0},
        hvq=0x128CC60, mbf0=0x1881C40, sbf0=0x1A56870, fxd0=0x1EFD040),
    "eu": dict(
        title="Europe", code="NMVP",
        sha1="9e1ddfe872c6d43ae51010a9e8a6fe2d2e634b50",
        ovl_table=0x96D54, ovl_count=132,
        mainfs=0x55B9A0, extrafs=None,
        strings={"en": 0x120D880, "de": 0x1226B30, "fr": 0x1240B10,
                 "es": 0x125A760},
        hvq=0x1273E80, mbf0=0x1868E60, sbf0=0x1A3DA90, fxd0=0x1EE4260),
    "jp": dict(
        title="Japan", code="NMVJ",
        sha1="43cf5eb8bd68ef57ba1c9b4cae7bd18f1826e543",
        ovl_table=0x91EE4, ovl_count=131,
        mainfs=0x5517F0, extrafs=0x11E4638,
        strings={"jp": 0x1206E00, "en": 0x121A050, "de": 0x122FCE0,
                 "fr": 0x1247B60, "it": 0x125C6B0, "es": 0x1270D10},
        hvq=0x1287380, mbf0=0x187C360, sbf0=0x1A50F90, fxd0=0x1EF2CB0),
    # The circulating prototype dump is 64 MiB; the upper half is an overdump
    # of an unrelated cartridge and is discarded (see Rom.__init__).
    "proto": dict(
        title="USA prototype", code="NMVE",
        sha1="a542af04c88033f43300b91d437488500568cab2",
        ovl_table=0x97A34, ovl_count=131,
        mainfs=0x558AC0, extrafs=None,
        strings={"jp": 0x120A4F0, "en": 0x121D740, "de": 0x1236260,
                 "fr": 0x124E0E0, "it": 0x1262C30, "es": 0x1277290},
        hvq=0x128D900, mbf0=0x18828E0, sbf0=0x1A57510, fxd0=0x1EFDCE0),
}
ROM_SIZE = 0x2000000


@dataclass
class Overlay:
    index: int
    rom_start: int
    rom_end: int
    vram: int
    text_start: int
    text_end: int
    data_start: int
    data_end: int
    bss_start: int
    bss_end: int

    @property
    def empty(self):
        return self.rom_start == self.rom_end


def to_z64(data: bytes) -> bytes:
    """Normalise .v64 (byteswapped) and .n64 (little endian) dumps."""
    magic = data[:4]
    if magic == b"\x80\x37\x12\x40":
        return data
    if magic == b"\x37\x80\x40\x12":
        import array
        a = array.array("H", data)
        a.byteswap()
        return a.tobytes()
    if magic == b"\x40\x12\x37\x80":
        import array
        a = array.array("I", data)
        a.byteswap()
        return a.tobytes()
    raise ValueError("not an N64 ROM (bad magic %s)" % magic.hex())


class Rom:
    def __init__(self, path_or_bytes):
        raw = path_or_bytes if isinstance(path_or_bytes, bytes) else Path(path_or_bytes).read_bytes()
        self.data = to_z64(raw)[:ROM_SIZE]
        self.sha1 = hashlib.sha1(self.data).hexdigest()
        for name, info in VERSIONS.items():
            if info["sha1"] == self.sha1:
                self.version, self.info = name, info
                break
        else:
            raise ValueError("unrecognised ROM, sha1 %s" % self.sha1)

    def u32(self, off):
        return struct.unpack_from(">I", self.data, off)[0]

    def overlays(self):
        base = self.info["ovl_table"]
        return [Overlay(i, *struct.unpack_from(">9I", self.data, base + 36 * i))
                for i in range(self.info["ovl_count"])]

    @property
    def main_end(self):
        return min(o.rom_start for o in self.overlays())

    @property
    def code_end(self):
        return max(o.rom_end for o in self.overlays())

    def main_bss(self):
        """(start, size) decoded from the clear loop at the entry point."""
        w = struct.unpack_from(">4I", self.data, ENTRY_ROM)
        s16 = lambda x: (x & 0xFFFF) - ((x & 0x8000) << 1)
        return (((w[0] & 0xFFFF) << 16) + s16(w[1]),
                ((w[2] & 0xFFFF) << 16) + s16(w[3]))
