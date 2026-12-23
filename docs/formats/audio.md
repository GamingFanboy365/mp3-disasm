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
(1344) and curves (9). A sample entry is 16 bytes: envelope offset, sample
rate, wave table offset, pan, volume. Envelopes and wave tables are libultra
structures.

**Not decoded:** the effect scripts are split into files but their commands are
not understood. The curves look like (time, value) lists, probably pitch or
volume shapes; that is inferred.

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
