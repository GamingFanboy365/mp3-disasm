# Audio

Tools: `tools/extract_audio.py`, library `tools/mp3/audio.py`. The sound data is
three blocks at the end of the ROM, all big endian, with offsets relative to
the block unless stated.

| | us | eu | jp | proto |
|---|---|---|---|---|
| MBF0 music | 1881C40 | 1868E60 | 187C360 | 18828E0 |
| SBF0 effects | 1A56870 | 1A3DA90 | 1A50F90 | 1A57510 |
| FXD0 reverb | 1EFD040 | 1EE4260 | 1EF2CB0 | 1EFDCE0 |

## MBF0: music

    00  "MBF0", u32 song count (131)
    10  two 32-byte player configurations (contain 7D00 = 32000 Hz)
    40  song entries, 16 bytes each:
          u8 0, u8 volume, u8 instrument bank, u8 0, u32 flags, u32 offset, u32 size
    ..  u32 ctl offset, ctl size, tbl offset, tbl size

Songs are libultra compressed sequences: 16 track offsets, a division of 480,
then the tracks. `FE hi lo n` repeats n bytes from `hi:lo` back, `FE FE` is a
literal FE, `FF 2E` starts a loop and `FF 2D` ends it. Notes carry their own
duration. Every one of the 914 loop ends points exactly just past a loop start.

The ctl part is a libultra `B1` bank file with 54 banks, 545 instruments and
1326 sounds, using 237 ADPCM waves in the tbl part. Every program change in
every song exists in the bank that song names.

## SBF0: effects and voices

A header at 40 gives the sample count, pointer block, wave data, effect scripts
(1344) and pitch curves (9). A sample entry is 16 bytes: envelope offset, sample
rate, wave table offset, pan, volume. Envelopes and wave tables are libultra
structures.

### Effect scripts

An effect starts with the number of its layers. From offset 8 each layer has 8 bytes:
a mask and the offset of its script in the script block. All layers play at once.

A script is a list of commands. The low 7 bits of a command byte are its number. If bit 7
is clear, a wait follows the operands, as a variable-length number of ticks (60 per
second). `sfx_channel_run_script` runs them through a table at `0x800A67E0` (USA).

| Command | Operands | Effect |
|---|---|---|
| `00` | | end, or return from `04` |
| `02` | count, s16 | loop: jump relative to this command |
| `03`, `04` | u32 | jump; call |
| `10`, `11` | s16 cents | key on; `11` key off, no operand |
| `12`, `13` | u16 | choose a sample |
| `14`, `15` | u8 | set, change volume |
| `16`, `17` | u8 | set, change panning |
| `19`, `1A` | s16 cents | set, change pitch |
| `1B` | u8 | reverb mix |
| `20` | shape, rate, u16 delay | vibrato: 1 sine, 2 triangle, 3 saw, 4 square, 5 random |
| `21` | s16 cents | depth of the vibrato |
| `22` | type, s16 cents, u16 ticks | slide to a pitch |
| `23`, `24`, `25` | u8 + u16; s16; none | start, scale, stop a pitch curve |
| `30`-`34` | u8, u8, u32, u32, u32 | volumes and times of the envelope |
| `35` | u16 | sample rate |
| `40`-`45` | 3, 3 or 5 bytes; none | random volume, panning, pitch: on, off |
| `50`-`5A` | 1 or 3 bytes | variables |

The nine curves are lists of (time, value) that command `23` plays as pitch.

`gba/puzzle-party-advance/sound_from_rom.py` plays the scripts that the puzzle needs. It leaves out
panning, reverb, slides, curves, random changes and variables.

## FXD0: reverb

Five presets, 208 (hex) bytes apart from offset 10: section count, delay length
in samples, then eight s32 per section. The field names (input, output,
feedback, feed-forward, gain, chorus rate and depth, low pass) follow the
libultra custom effect layout and are inferred from the values.

## ADPCM check

Looped waves store the 16 decoded samples at the loop start, which tests the
decoder independently. In the us ROM 186 of 189 looped effect samples and 172
of 176 looped instrument waves match exactly. Of the three effect mismatches,
416 differs by 1 in one clamped value; 115 and 356 differ slightly throughout.

## Differences between ROMs

* Music is identical in us, jp and proto. The European block differs only in
  the player configuration.
* Effects are identical in us, eu and proto. The Japanese ROM has 548 samples
  instead of 549: number 211 of the others (22050 Hz, 18892 bytes) is
  missing.
* Reverb presets are identical everywhere.

## Unused or placeholder data

* 47 of the 131 song numbers (0, 5, 12, 14, 17, 34, 35, 37, 39, 43, 75, 80-100,
  116-130) share one 107-byte sequence: one track, two notes, C4 then C5. It is
  a placeholder. Song 0 is one of them, and instrument bank 0, which holds a
  single instrument, is used by nothing else.
* Songs 105 and 106 are the same data.
* Four pairs of effect samples share data: 68/106, 118/122, 252/256, 268/270.

Not established: whether each of the 83 real songs, or each effect, is ever
requested by the game.

## Output

MIDI files keep notes, tempo, controllers and loop points but not the
instruments, so they sound different from the game in an ordinary player.
Instrument waves are written at 32000 Hz, the bank rate; their true pitch
depends on each sound's base key.
