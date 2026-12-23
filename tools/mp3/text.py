"""Message bank parsing and the game's two text encodings.

The character tables were read off the ROM's own 10x12 fonts (MainFS 0/43 for
Japanese, 0/44 for every other language) and the control codes off the message
interpreter; see docs/formats/text.md.
"""
import re
import struct
from collections import defaultdict

_ICONS = dict(zip(range(0x21, 0x2D), (
    "A", "B", "CUp", "CRight", "CLeft", "CDown", "Z", "Stick", "Coin", "Star", "Start", "R")))
_CONTROL = {0x0B: "page", 0x0C: "opt", 0x0D: "/opt", 0x0E: "tab", 0x0F: "em", 0x16: "/em",
            0x10: "sp", 0x17: "newline2", 0x19: "/color", 0xFF: "wait"}
_CONTROL.update({i: "color%d" % i for i in range(9)})
_CONTROL.update({0x11 + i: "arg%d" % i for i in range(5)})
_CONTROL.update({k: "icon:" + v for k, v in _ICONS.items()})
SKIP = 0x18                                      # interpreter skips one operand byte

_COMMON = {0x0A: "\n", 0x1A: "\u3000", 0x20: " ", 0x3A: "\u24ea", 0x3B: "\u2606",
           0x3C: "+", 0x3D: "-", 0x3E: "\u00d7", 0x3F: "\u2192", 0x5F: "/", 0x7B: ":",
           0x7C: "%", 0x7D: "\u30fb", 0x5B: "\u201d", 0x5C: "'", 0x5D: "(", 0x5E: ")",
           0xC2: "!", 0xC3: "?", 0xC4: "\u2049", 0xC5: "\u203c", 0xFE: "\u2026"}
for _r in ("09", "AZ", "az"):
    _COMMON.update({c: chr(c) for c in range(ord(_r[0]), ord(_r[1]) + 1)})


def _row(start, chars):
    return {start + i: c for i, c in enumerate(chars) if c != "_"}


WESTERN = dict(_COMMON)
WESTERN.update(_row(0x7E, "&"))
WESTERN.update({0x82: ",", 0x83: "\u3002", 0x84: "\u2014", 0x85: ".", 0x86: "_",
                0x80: "\u201a", 0x81: "\u00b0", 0xC0: "\u201c"})
WESTERN.update(_row(0x91, "ÄÖÜßÀÁÈÉÌÍÒÓÙÚÑ"))
WESTERN.update({0xA0 + i: chr(0xFF10 + i) for i in range(10)})   # large digits
WESTERN.update({0xC1: "\u201e", 0xC6: "¿", 0xC7: "¡"})
WESTERN.update(_row(0xD1, "àâäçèéêëîïôöùûüáìíòóúñ"))

JAPANESE = dict(_COMMON)
JAPANESE.update({0x80: "゛", 0x81: "゜", 0x82: "、", 0x83: "。", 0x84: "ー", 0x85: ".",
                 0xC0: "『", 0xC1: "』", 0x1A: "\u3000", 0x20: " "})
JAPANESE.update(_row(0x86, "をぁぃぅぇぉゃゅょっ"))
JAPANESE.update(_row(0x91, "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほ"
                           "まみむめもやゆよらりるれろわん"))
JAPANESE.update(_row(0xC6, "ヲァィゥェォャュョッ"))
JAPANESE.update(_row(0xD1, "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホ"
                           "マミムメモヤユヨラリルレロワン"))

_TOKEN = re.compile(r"\{([^}]*)\}|(.)", re.S)


def table(language):
    return JAPANESE if language == "jp" else WESTERN


def decode(b, language):
    """bytes -> readable text; anything without a glyph becomes {xNN}."""
    t = table(language)
    out, i = [], 0
    while i < len(b):
        c = b[i]
        i += 1
        if c == SKIP and i < len(b):
            out.append("{skip:%02X}" % b[i])
            i += 1
        elif c in t:
            out.append(t[c])
        elif c in _CONTROL:
            out.append("{%s}" % _CONTROL[c])
        else:
            out.append("{x%02X}" % c)
    return "".join(out)


_REVERSE = {}


def encode(s, language):
    key = "jp" if language == "jp" else "west"
    if key not in _REVERSE:
        _REVERSE[key] = {v: k for k, v in table(language).items()}
    rev = _REVERSE[key]
    ctl = {v: k for k, v in _CONTROL.items()}
    out = bytearray()
    for tok, ch in _TOKEN.findall(s):
        if ch:
            out.append(rev[ch])
        elif tok in ctl:
            out.append(ctl[tok])
        elif tok.startswith("skip:"):
            out += bytes([SKIP, int(tok[5:], 16)])
        elif re.fullmatch("x[0-9A-F]{2}", tok):
            out.append(int(tok[1:], 16))
        else:
            raise ValueError("unknown token {%s}" % tok)
    return bytes(out)


def parse_file(b):
    """One bank file -> [string bytes without terminator].

    file := u32 count; u32 offset[count]; entries
    entry := u16 (strlen + 2); bytes; NUL; pad to even
    """
    n = struct.unpack_from(">I", b)[0]
    out = []
    for o in struct.unpack_from(">%dI" % n, b, 4):
        ln = struct.unpack_from(">H", b, o)[0] - 2
        if b[o + 2 + ln] != 0:
            raise ValueError("unterminated string at %X" % o)
        out.append(b[o + 2:o + 2 + ln])
    return out


def build_file(strings):
    body, offs = bytearray(), []
    base = 4 + 4 * len(strings)
    for s in strings:
        offs.append(base + len(body))
        body += struct.pack(">H", len(s) + 2) + s + b"\0"
        if len(body) & 1:
            body += b"\0"
    return struct.pack(">I%dI" % len(strings), len(strings), *offs) + bytes(body)


def compose(s):
    """Merge the free-standing (han)dakuten the Japanese font uses, for display."""
    import unicodedata
    return unicodedata.normalize("NFC", s.replace("゛", "\u3099").replace("゜", "\u309a"))


def duplicates(banks):
    """{lang: [other langs with identical contents]}"""
    seen = defaultdict(list)
    for k, v in banks.items():
        seen[tuple(v)].append(k)
    return [v for v in seen.values() if len(v) > 1]
