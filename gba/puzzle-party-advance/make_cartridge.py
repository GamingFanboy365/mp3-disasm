#!/usr/bin/env python3
"""Write the cartridge header into the finished GBA file and check the file.

    make_cartridge.py puzzle.bin puzzle.gba
"""
import re
import struct
import sys
import zlib
from pathlib import Path

# The BIOS compares these 156 bytes with its own copy and starts nothing else, so
# every GBA program holds them. They are Nintendo's and not under this
# repository's licence.
LOGO = bytes.fromhex(
    "24FFAE51699AA2213D84820A84E409AD11248B98C0817F21A352BE199309CE20"
    "10464A4AF82731EC58C7E83382E3CEBF85F4DF94CE4B09C194568AC01372A7FC"
    "9F844D73A3CA9A615897A327FC039876231DC7610304AE56BF38840040A70EFD"
    "FF52FE036F9530F197FBC08560D68025A963BE03014E38E2F9A234FFBB3E0344"
    "780090CB88113A9465C07C6387F03CAFD625E48B380AAC7221D4F807")
TITLE, CODE, MAKER = b"PUZZLEADV", b"CMPE", b"00"


def finish(b):
    b = bytearray(b)
    b[0x04:0xA0] = LOGO
    b[0xA0:0xB2] = TITLE.ljust(12, b"\0") + CODE + MAKER
    b[0xB2] = 0x96
    b[0xB3:0xC0] = bytes(13)
    b[0xBD] = (-sum(b[0xA0:0xBD]) - 0x19) & 0xFF
    size = 1 << (len(b) - 1).bit_length()
    return bytes(b) + b"\xFF" * (size - len(b))


def check(b):
    """Raises if a real GBA or a flash cart could stumble over the file."""
    assert b[3] == 0xEA, "no ARM branch at the start"
    assert zlib.crc32(b[4:0xA0]) == 0xD0BEB55E, "boot logo"
    assert b[0xB2] == 0x96 and b[0xB3] == 0, "fixed values"
    assert (sum(b[0xA0:0xBE]) + 0x19) & 0xFF == 0, "header checksum"
    marks = [m.start() for m in re.finditer(rb"(SRAM|EEPROM|FLASH|FLASH512|FLASH1M)_V\d\d\d", b)]
    assert len(marks) == 1 and marks[0] % 4 == 0, "save marker %s" % marks
    assert struct.unpack_from("<I", b, 0)[0] & 0xFFFFFF < 0x100, "entry point"


def main():
    src, dst = map(Path, sys.argv[1:3])
    b = finish(src.read_bytes())
    check(b)
    dst.write_bytes(b)
    print("%s: %d KB" % (dst, len(b) // 1024))


if __name__ == "__main__":
    main()
