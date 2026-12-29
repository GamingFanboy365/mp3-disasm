"""The two checksum words of the N64 header.

The boot code (IPL3) adds up the first 1 MB after itself and stops if the
result differs from the header, so a ROM with changed code needs new words. The
start value depends on the lock-out chip the boot code belongs to. All versions
of this game use the most common one, the 6102 (7101 in PAL regions).
"""
import struct
import zlib

IPL3_CRC32 = 0x90BB6CB5
SEED = 0xF8CA4DDC
START, LENGTH = 0x1000, 0x100000


def header_crc(d):
    if zlib.crc32(bytes(d[0x40:0x1000])) != IPL3_CRC32:
        raise ValueError("unknown boot code")
    m = 0xFFFFFFFF
    t1 = t2 = t3 = t4 = t5 = t6 = SEED
    for w in struct.unpack_from(">%dI" % (LENGTH // 4), d, START):
        s = t6 + w & m
        if s < t6:
            t4 = t4 + 1 & m
        t6 = s
        t3 ^= w
        n = w & 31
        r = (w << n | w >> 32 - n) & m if n else w
        t5 = t5 + r & m
        t2 ^= r if t2 > w else t6 ^ w
        t1 = t1 + (t5 ^ w) & m
    return t6 ^ t4 ^ t3, t5 ^ t2 ^ t1
