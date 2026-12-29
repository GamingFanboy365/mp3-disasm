# Running on a real GBA

What a real GBA with a flash cart needs beyond an emulator, and where this game does
it. **Nobody has tried it on a real GBA yet**: everything here was tested in mGBA only.

## 1. Cartridge header

`make_cartridge.py` writes the logo, title `PUZZLEPRO`, code `CMPE`, the fixed value 0x96
and the checksum into the finished file, then checks that file again.

## 2. Start-up

`crt0.S` takes nothing for granted. It turns off interrupts, all DMA channels, timers and
sound, blanks the screen, clears the background, window, mosaic and blending registers,
sets both stack pointers, copies code and data to IWRAM and clears the rest. Video memory
is filled before the screen is turned on.

*Test `dirty_start`:* restarts the running game with random IWRAM, video memory and
registers, and compares the picture with a clean start.

## 3. Cartridge speed

`cartbus.c` runs from IWRAM. It adds up the first 64 KB of the ROM, which hold the whole
program, at the slow timing (`WAITCNT` 0x0003), then four times at the fast one (0x4317),
and stays with the slow one if any sum differs. Select held at power-on skips the test
and stays slow. `make TIMING=fail` builds a cartridge that always fails the test.

*Test `timing`:* the game runs at full speed with either setting.

## 4. Saves

One marker, `SRAM_V113`, at an aligned address; the header check makes sure there is no
other. SRAM is read and written byte by byte, at 8 wait cycles. Two copies are kept, each
with a checksum, so a save cut short by a power loss or a snapshot of the loader leaves
one good copy. Records are written on the result screen, where nothing depends on time.

*Tests `records`, `bad_saves`:* power off and on; empty, 0xFF, random and damaged saves.

## 5. Memory

`gba.ld` stops the build if IWRAM data go beyond 0x03007500. They end near 0x03001500.
EWRAM is not used. *Test `stack`:* about 500 bytes of stack are used at most.

## 6. Interrupts

Only VBlank is used. The handler acknowledges it in `IF` and in the BIOS word at
0x03007FF8, so that `VBlankIntrWait` returns.

## 7. Video and DMA

- Video memory, palettes and OAM get only 16-bit and 32-bit writes.
- OAM, text and display registers change right after VBlank begins. Larger loads happen
  with the screen blanked.
- ROM copies use DMA3 and wait until it has finished. **A trap found here:** writing 0 to
  `DMA3CNT` right after starting it stops the copy, since DMA starts two cycles later.
- The sound DMAs are stopped before their source changes. When the music loops, the new
  source is set between two refills of the FIFO, because the FIFO still holds samples.

## 8. Code

Thumb from ROM, ARM from IWRAM, long calls between them. No pointer is cast to a wider
type unless its data are aligned.

## Before a release

| Test | State |
|---|---|
| Header of the final file | passes |
| mGBA, fresh start, full speed | passes |
| Forced-failure build, Select at power-on | passes, slow timing used |
| Save, power off, load; old and broken saves | passes |
| Same source and ROM give the same file | yes |
| A second compiler version | not tried, only GCC 13.2 |
| VBA-M or another emulator | not tried |
| The real BIOS | not tried, mGBA's replacement was used |
| A real GBA | not tried |

If it fails on hardware, these help to find out why: the GBA model, the flash cart and
its firmware, which extras of its loader were on, whether the screen was white, frozen at
the logo or crashed later, and whether holding Select at power-on changes it.
