@ Start-up code. A flash cart's menu may start the game with the hardware in any
@ state, so nothing is taken for granted (HARDWARE.md, part 2).
    .syntax unified
    .section .start, "ax"
    .arm
    .global _start
_start:
    b       reset
    .space  156                         @ boot logo, filled in by make_cartridge.py
    .space  32                          @ title, codes and checksum, likewise

reset:
    msr     cpsr_c, #0xDF               @ system mode, interrupts off
    ldr     r0, =0x04000000
    mov     r1, #0
    str     r1, [r0, #0x208]            @ IME
    add     r2, r0, #0x200
    strh    r1, [r2]                    @ IE
    mov     r2, #0x80
    strh    r2, [r0]                    @ forced blank
    mvn     r2, #0
    add     r3, r0, #0x200
    strh    r2, [r3, #2]                @ acknowledge everything in IF

    add     r2, r0, #0xB0               @ DMA 0-3 off
    strh    r1, [r2, #0x0A]
    strh    r1, [r2, #0x16]
    strh    r1, [r2, #0x22]
    strh    r1, [r2, #0x2E]
    add     r2, r0, #0x100              @ timers 0-3 off
    str     r1, [r2]
    str     r1, [r2, #4]
    str     r1, [r2, #8]
    str     r1, [r2, #12]

    strh    r1, [r0, #4]                @ DISPSTAT
    mov     r2, #8                      @ backgrounds, windows, mosaic
1:  strh    r1, [r0, r2]
    add     r2, r2, #2
    cmp     r2, #0x4E
    bne     1b
    strh    r1, [r0, #0x50]             @ blending
    strh    r1, [r0, #0x52]
    strh    r1, [r0, #0x54]
    mov     r2, #0x100                  @ BG2/BG3 matrices to 1.0
    strh    r2, [r0, #0x20]
    strh    r2, [r0, #0x26]
    strh    r2, [r0, #0x30]
    strh    r2, [r0, #0x36]
    add     r3, r0, #0x84
    strh    r1, [r3]                    @ sound off, which clears its registers
    strh    r1, [r0, #0x82]

    msr     cpsr_c, #0xD2               @ IRQ mode
    ldr     sp, =__sp_irq
    msr     cpsr_c, #0x1F               @ system mode; IME still holds interrupts back
    ldr     sp, =__sp_sys

    ldr     r0, =__iwram_load           @ code and data to IWRAM
    ldr     r1, =__iwram_start
    ldr     r2, =__iwram_end
2:  cmp     r1, r2
    ldrlo   r3, [r0], #4
    strlo   r3, [r1], #4
    blo     2b
    ldr     r1, =__bss_start
    ldr     r2, =__bss_end
    mov     r3, #0
3:  cmp     r1, r2
    strlo   r3, [r1], #4
    blo     3b

    ldr     r0, =main
    mov     lr, pc
    bx      r0
4:  b       4b
    .pool

@ The BIOS calls this in IRQ mode. Only VBlank is ever enabled.
    .section .iwram, "ax"
    .arm
    .global irq_entry
irq_entry:
    mov     r12, #0x04000000
    add     r3, r12, #0x200
    ldrh    r0, [r3, #2]                @ IF
    ldrh    r1, [r3]                    @ IE
    and     r0, r0, r1
    strh    r0, [r3, #2]                @ acknowledge
    ldr     r2, =0x03007FF8             @ and tell the BIOS
    ldrh    r1, [r2]
    orr     r1, r1, r0
    strh    r1, [r2]
    tst     r0, #1
    bxeq    lr
    ldr     r3, =on_vblank
    bx      r3
    .pool
