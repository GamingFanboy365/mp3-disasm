# Text

Tools: `tools/extract_text.py`, library `tools/mp3/text.py`. Addresses are for
the US ROM unless stated.

## Banks

A message bank is a flat file table (`u32 count, u32 offsets[]`, same container
as the main file system) of LZSS files, one file per scene or topic. Each file:

    u32 count
    u32 offset[count]          from the start of the file
    entry: u16 length + 2, bytes, 00, padded to an even size

Rebuilding every file of every bank from the extracted text gives the original
decompressed bytes.

| ROM | bank | start | files | strings | content |
|---|---|---|---|---|---|
| us, proto | jp | 1209850, 120A4F0 | 104 | 2663 | this game, Japanese |
| us, proto | en | 121CAA0, 121D740 | 101 | 2631 | this game, English |
| us, proto | de, fr, it, es | see `rom.info` | 107 each | 1833 each | **previous game** |
| eu | en, de, fr, es | 120D880, 1226B30, 1240B10, 125A760 | 102 each | 2693 each | this game |
| jp | jp | 1206E00 | 104 | 2663 | this game, Japanese |
| jp | en, de, fr, it, es | see `rom.info` | 107 each | 1833 each | **previous game** |

File and string numbers do not line up between the three layouts (Japanese,
US English, European), because files were inserted and moved.

## Language selection

A byte (800CC0C9 us, 800CEF19 proto, 800C20A1 jp, 800CBF49 eu) picks the bank
when the message system starts (8005A770 in the US ROM). Values of 0 or above 6
become 2.

| value | us, proto | eu | jp |
|---|---|---|---|
| 1 | jp | - | always 1 |
| 2 | en | en | |
| 3 | fr | fr | |
| 4 | de | de | |
| 5 | es | es | |
| 6 | it | - | |

* us, proto: start-up code stores the constant 2 (8004FD14 in us). No other
  direct store was found in the main segment or any overlay, so 1 and 3-6 are
  never selected in normal play.
* jp: the byte is read and then overwritten with 1. Only the Japanese bank's
  address appears in code; the other five banks are not referenced at all.
* eu: the value is copied from a settings byte at 800D082A, which one overlay
  writes (801063FC).

"No other store" rests on a scan for `lui`/offset pairs. A write through a
computed pointer would not show up.

## Characters

Fonts are MainFS 0/43 (Japanese) and 0/44 (everything else): a 16-byte header
of offsets, RGBA16 palettes, 10x12 8-bit icons, then 10x12 4-bit glyphs, 60
bytes each, starting at character 30. The tables in `text.py` were read from
those glyphs. 0/43 is the same in all four ROMs; the Japanese ROM has a
different 0/44.

* 30-39, 41-5A and 61-7A match ASCII. Punctuation does not: 3D `-`, 3E `×`,
  5B `”`, 5C `'`, 5D `(`, 5E `)`, 7B `:`, 82 `,`, 85 `.`, C2 `!`, C3 `?`,
  FE `…`. 3A is a coin-like "0" and 3B a star.
* Western accents: 91-9F upper case and sharp s, D1-E6 lower case, C6 `¿`,
  C7 `¡`. A0-A9 are a second, larger set of digits.
* Japanese: 86-8F small hiragana, 91-BD hiragana, C6-CF small katakana, D1-FD
  katakana. Voicing marks are separate characters (80, 81) after the kana. The
  `.txt` output joins them, the `.json` output keeps them apart.
* 21-2C draw icons: A, B, C up/right/left/down, Z, stick, coin, star, Start, R.
* Glyphs are fixed width in Japanese mode. Otherwise a 256-byte table at
  800A2194 gives each width.

## Control codes

| byte | escape | meaning | basis |
|---|---|---|---|
| 00 | | end of string | code |
| 01-08 | `{color1}`.. | text colour (value - 1); 00 is only a terminator | code |
| 0A | newline | new line; can pause when the window is full | code |
| 0B | `{page}` | clear the window | code |
| 0C, 0D | `{opt}` `{/opt}` | start and end of a selectable choice (24 at most) | code |
| 0E | `{tab}` | move to the next tab stop | code |
| 0F, 16 | `{em}` `{/em}` | set and clear one window flag; always wraps highlighted words | code; purpose inferred |
| 10, 20 | `{sp}`, space | space | code |
| 11-15 | `{arg0}`.. | insert string parameter 0-4 | code |
| 17 | `{newline2}` | second newline type; not seen in any script | code |
| 18 | `{skip:NN}` | skipped with the byte after it; not seen in any script | code |
| 19 | `{/color}` | default colour | code |
| 1A | ideographic space | fixed-width space | code |
| FF | `{wait}` | arrow, wait for a button | glyph and use |

## Unused text

* **The previous game's script.** All 107-file banks are Mario Party 2 text.
  In the Japanese ROM's English bank, "Pirate Land", "Western Land", "Space
  Land", "Mystery Land" and "Horror Land" occur 9 times each, "Mini-Game
  Coaster" 5 times, and "Millennium Star", "Waluigi", "Daisy" and "Game Guy"
  never. This game's English bank is the exact reverse. The de, fr, it and es
  banks have the same shape and are byte-identical in us, jp and proto. An
  Italian translation of *this* game is not in any of the four ROMs.
* **The full Japanese script in us and proto**, identical to the Japanese
  ROM's bank, with its font. Selecting it needs the language byte set to 1.
* **Blank entries.** File 0 of every bank is one empty string. The us English
  bank has 50 entries with no visible text and the Japanese bank 37. No
  "dummy" or "test" markers were found.

Not established: whether each individual string of the active banks is used.
That needs every message call in the overlays to be traced.
