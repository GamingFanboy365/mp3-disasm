"""Hudson offset-table filesystems (MainFS, string banks, HVQ).

table := u32 count; u32 offset[count]   (offsets relative to the table)

* MainFS       table of directories, each a table of files; a file is
               u32 size, u32 compression, payload.
* String bank  table of files.
* HVQ          table of raw blobs, the last entry marks the end.
"""
import struct

from .codec import decompress


def table(d, off):
    n = struct.unpack_from(">I", d, off)[0]
    return [off + o for o in struct.unpack_from(">%dI" % n, d, off + 4)]


class File:
    __slots__ = ("rom", "off", "size", "ctype")

    def __init__(self, rom, off):
        self.rom, self.off = rom, off
        self.size, self.ctype = struct.unpack_from(">II", rom, off)

    def read(self):
        return decompress(self.rom, self.off + 8, self.size, self.ctype)[0]

    def read_with_end(self):
        return decompress(self.rom, self.off + 8, self.size, self.ctype)


def main_fs(rom):
    """[[File, ...], ...] indexed as [dir][file]."""
    return [[File(rom.data, f) for f in table(rom.data, d)]
            for d in table(rom.data, rom.info["mainfs"])]


def flat_fs(rom, off):
    return [File(rom.data, f) for f in table(rom.data, off)]
