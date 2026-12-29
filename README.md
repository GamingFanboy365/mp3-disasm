# Mario Party 3 disassembly

A matching disassembly of **Mario Party 3** (Nintendo 64). It covers the USA,
Europe and Japan releases and the circulating USA prototype. Every version is
split into labelled assembly that rebuilds a byte-identical ROM.

This is a *disassembly*, not a decompilation: the output is MIPS assembly with
symbols and documentation, and there is no C.

You must supply your own ROM. No game code, graphics, sound or text is stored
in this repository; the tools produce all of it from your ROM.

## Progress

<!-- progress:begin -->
| | USA | Europe | Japan | USA prototype |
|---|---|---|---|---|
| **Rebuilds byte-identical** | ✅ yes | ✅ yes | ✅ yes | ✅ yes |
| **Code disassembled** | `████████████████████` 100.00%<br>5,256,720 / 5,256,720 bytes | `████████████████████` 100.00%<br>5,270,336 / 5,270,336 bytes | `████████████████████` 100.00%<br>5,233,520 / 5,233,520 bytes | `████████████████████` 100.00%<br>5,259,632 / 5,259,632 bytes |
| **Functions named** | `████████████████████` 100.00%<br>11,749 / 11,749 | `████████████████████` 100.00%<br>11,754 / 11,754 | `████████████████████` 100.00%<br>11,654 / 11,654 | `████████████████████` 100.00%<br>11,754 / 11,754 |
| **Overlays identified** | `████████████████████` 100.00%<br>130 / 130 | `████████████████████` 100.00%<br>131 / 131 | `████████████████████` 100.00%<br>130 / 130 | `████████████████████` 100.00%<br>130 / 130 |
| **MainFS files decoded** | `████████████████████` 100.00%<br>4,767 / 4,767 | `████████████████████` 100.00%<br>4,777 / 4,777 | `████████████████████` 100.00%<br>4,761 / 4,761 | `████████████████████` 100.00%<br>4,767 / 4,767 |
<!-- progress:end -->

What each row measures is described at the top of
[`tools/progress.py`](tools/progress.py). In short:

- **Code disassembled** counts the bytes of code that the assembly holds as
  instructions instead of raw data. It includes the RSP microcode and the padding
  between functions, but not data that has only been split and labelled.
- **Functions named** counts functions that have a descriptive name instead of
  `func_XXXXXXXX`. The names are ours, and those marked `inferred` rest on weaker
  evidence. Some only say that a function is empty or unused (`unused_empty`,
  `unused_return_zero`) or that its purpose is unknown (`snd_get_unknown_72`),
  so 100% does not mean that all code is understood.
- **MainFS files decoded** counts files whose format the tools read and convert.
  It covers the game's main file archive, not code, text or audio.

Refresh the table with `make progress`.

## Supported ROMs

Any byte order (`.z64`, `.v64`, `.n64`) works; the version is detected.

| Version | Directory | Internal code | SHA-1 (big-endian) |
|---|---|---|---|
| USA | `us` | NMVE | `6beb80ff822b96bcf85dcdb512e8b2b7969d8259` |
| Europe (En, Fr, De, Es) | `eu` | NMVP | `9e1ddfe872c6d43ae51010a9e8a6fe2d2e634b50` |
| Japan | `jp` | NMVJ | `43cf5eb8bd68ef57ba1c9b4cae7bd18f1826e543` |
| USA prototype (first 32 MiB) | `proto` | NMVE | `a542af04c88033f43300b91d437488500568cab2` |

The prototype circulates as a 64 MiB dump. Its upper half belongs to an
unrelated game and is ignored.

## Building

Requires Python 3.9+, `make` and MIPS binutils
(`apt install binutils-mips-linux-gnu`).

```sh
make setup BASEROM=/path/to/rom.z64   # split, assemble, link, compare SHA-1
make VERSION=us                       # rebuild after editing asm/us
```

`asm/<version>/` holds the disassembly, one directory per overlay, and
`build/<version>/mp3_<version>.z64` the rebuilt ROM.

## Extracting assets

```sh
make assets BASEROM=/path/to/rom.z64
```

Everything lands in `build/<version>/assets/`. Each extractor also runs on its
own and has `--help`:

| Script | Output |
|---|---|
| `tools/extract_files.py` | every MainFS file, decompressed, plus a manifest |
| `tools/extract_sprites.py` | sprites and metasprites: PNG sheets, animated GIFs, JSON |
| `tools/extract_models.py` | 3D models: PNG previews, OBJ/MTL, textures, contact sheets |
| `tools/extract_motions.py` | animations as JSON; `--previews` renders them as animated GIFs (minutes) |
| `tools/extract_backgrounds.py` | board and minigame backgrounds and screenshots as PNG |
| `tools/extract_misc.py` | board layouts as JSON and maps, loose textures, fonts |
| `tools/extract_text.py` | all message banks, round-trippable |
| `tools/extract_audio.py` | songs as MIDI, samples as WAV |

## Mini-game ROMs

```sh
tools/make_minigame_rom.py rom.z64 --list
tools/make_minigame_rom.py rom.z64 coconut-conk
```

makes a ROM that holds one mini-game and starts straight into it, out of your own
ROM. [How it works](docs/minigame-roms.md). Nothing it writes may be shared.

## Mario Puzzle Party Advance

[`gba/puzzle-party-advance`](gba/puzzle-party-advance/README.md) is a new Game Boy
Advance version of Mario's Puzzle Party Pro, with the five best scores on its title
screen. It is written in C from what the disassembly shows, and takes graphics and sound
from your own ROM.

## Documentation

The [wiki](wiki/README.md) has an article for every item, character, duel partner,
board and mini-game. The pages below are about the formats and the code.

- [ROM map](docs/rom-map.md) and [compression](docs/compression.md)
- [Main segment](docs/main-segment.md): boot, scene loop, services, libraries
- [RSP microcode](docs/rsp.md): the graphics and audio programs
- [Overlays](docs/overlays.md): what each of the 130 code overlays is
- [Unused content](docs/unused.md) and [unused graphics and models](docs/unused-assets.md)
- [Version differences](docs/version-differences.md), prototype included
- [Emulator tests](docs/emulator-tests.md) of the debug menus, unused code and bugs
- [Mini-game ROMs](docs/minigame-roms.md): each mini-game on its own, and what it uses
- [GBA hardware checklist](docs/GBA-HARDWARE-CHECKLIST.md): what a GBA game needs to run
  on a real console with a flash cart
- Formats: [sprites](docs/formats/sprite.md), [models](docs/formats/hmf.md),
  [motions](docs/formats/motion.md), [backgrounds](docs/formats/hvq.md),
  [text](docs/formats/text.md), [audio](docs/formats/audio.md),
  [board layouts, textures and fonts](docs/formats/misc.md)

## Layout

```
config/<version>/   splat configuration and symbol names
docs/               documentation of formats and code
wiki/               articles about the game: items, characters, boards, mini-games
tools/              build, extraction and analysis scripts
gba/puzzle-party-advance/  Mario Puzzle Party Advance for GBA
asm/ assets/ build/ generated from your ROM, never committed
```

## Names

Names are written for the USA version and carried to the others by tools, so do
not edit the other versions' symbol files by hand. Functions with the same code
are paired first; the rest are matched by similarity, in order, between
neighbours that are already paired (`tools/mp3/match.py`).

| Edit | For | Then run |
|---|---|---|
| `config/us/symbol_addrs.txt` | main segment | `tools/port_symbols.py ROM_US ROM...` |
| `config/us/names/<overlay>.csv` | functions of one overlay | `tools/name_overlays.py ROM_US ROM...` |
| `config/<version>/names/main.csv` | main segment functions the USA version lacks | `tools/port_symbols.py ROM_US ROM...` |
| `config/<version>/names/<overlay>.csv` | overlay functions the USA version lacks | `tools/name_overlays.py ROM_US ROM...` |
| `tools/mp3/rsp_names.py` | routines of the RSP microcode, all versions | `tools/setup.py --regen ROM` |
| `config/overlays.csv` | overlays themselves | `tools/setup.py --regen ROM`, then `name_overlays.py` |

Finish with `tools/setup.py --regen ROM` to split and verify again. The tools
need the versions they work on to be set up first, and `port_symbols.py` goes
before `name_overlays.py`. New names can change where functions are split, so
repeat until the symbol files no longer change.

Library functions carry their SDK names; all other names are our own
descriptions. Names marked `inferred` rest on weaker evidence than the rest, and
none has been checked against original source code.

## Licence

The scripts, configuration, symbol names and documentation written for this
project are dedicated to the public domain under [CC0 1.0](LICENSE). That
cannot and does not extend to the game itself: Mario Party 3, and anything the
tools extract or rebuild from a ROM, belongs to its respective copyright
holders. This project is not affiliated with or endorsed by them.
