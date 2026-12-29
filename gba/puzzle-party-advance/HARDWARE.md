# Running on a real GBA

What a real GBA with a flash cart needs beyond an emulator (the general list is the
[checklist](../../docs/GBA-HARDWARE-CHECKLIST.md)), and where this game does
it. On a real EZ-Flash Omega the game runs, saves, and "Return to menu" works. Everything
else here was tested in mGBA only.

## 1. Cartridge header

`make_cartridge.py` writes the logo, title `PUZZLEADV`, code `CMPE`, the fixed value 0x96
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

*Tests `records`, `bad_saves`, `old_save`:* power off and on; empty, 0xFF, random and
damaged saves; a save of version 1, which had no list for Speed Up.

## 5. Memory

`gba.ld` stops the build if IWRAM data go beyond 0x03007500. They end near 0x03003D00.
EWRAM is not used. *Test `stack`:* about 500 bytes of stack are used at most.

## 6. Interrupts

Only VBlank is used. The handler acknowledges it in `IF` and in the BIOS word at
0x03007FF8, so that `VBlankIntrWait` returns.

## 7. Video and DMA

- Video memory, palettes and OAM get only 16-bit and 32-bit writes.
- OAM, text and display registers change right after VBlank begins. Larger loads happen
  with the screen blanked.
- Text is drawn into IWRAM, and only the tiles in use are copied. *Test `full_screens`:*
  no picture is late even with the longest texts and a full board.
- ROM copies use DMA3 and wait until it has finished. **A trap found here:** writing 0 to
  `DMA3CNT` right after starting it stops the copy, since DMA starts two cycles later.
- The sound DMAs are stopped before their source changes. When the music loops, the new
  source is set between two refills of the FIFO, because the FIFO still holds samples.

## 8. Code

Thumb from ROM, ARM from IWRAM, long calls between them. No pointer is cast to a wider
type unless its data are aligned.

## 9. Return to the menu

`exit_to_loader` in `cartbus.c` turns off interrupts, DMA, timer and sound, and sets the
slow cartridge timing. Then it makes six writes, which on an EZ-Flash IV or Omega unlock
the page register and select page 0x8000, the cartridge's own loader:

| Address | Value |
|---|---|
| 0x09FE0000 | 0xD200 |
| 0x08000000 | 0x1500 |
| 0x08020000 | 0xD200 |
| 0x08040000 | 0x1500 |
| 0x09880000 | page |
| 0x09FC0000 | 0x1500 |

After the last write the game is gone from the address space, so all of this runs from
IWRAM. The BIOS then clears memory and registers and restarts. The records are saved
before.

The sequence is the one in EZ-Flash's published Omega kernel; the emulator PocketNES
leaves in the same way.

*Test `loader`:* a pretended cartridge swaps the whole ROM for a small program after
exactly these writes; that program starts and finds the hardware quiet. A player has
confirmed that it works on a real EZ-Flash Omega; an EZ-Flash IV has not been tried.

## Before a release

| Test | State |
|---|---|
| Header of the final file | passes |
| mGBA, fresh start, full speed | passes |
| Forced-failure build, Select at power-on | passes, slow timing used |
| Save, power off, load; old and broken saves | passes; saving also works on a real Omega |
| Return to the menu | passes with a pretended EZ-Flash, works on a real Omega |
| Same source and ROM give the same file | yes |
| A second compiler version | not tried, only GCC 13.2 |
| VBA-M or another emulator | not tried |
| The real BIOS | not tried, mGBA's replacement was used |
| Real hardware | starts from an EZ-Flash Omega and saves; sound and long play not reported yet |

If it fails on hardware, these help to find out why: the GBA model, the flash cart and
its firmware, which extras of its loader were on, whether the screen was white, frozen at
the logo or crashed later, and whether holding Select at power-on changes it.
