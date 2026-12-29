/* Everything runs from ROM except .iwram; no EWRAM is used. */
OUTPUT_ARCH(arm)
ENTRY(_start)

MEMORY {
    rom   (rx)  : ORIGIN = 0x08000000, LENGTH = 32M
    iwram (rwx) : ORIGIN = 0x03000000, LENGTH = 32K
}

__sp_sys = 0x03007F00;
__sp_irq = 0x03007FA0;

SECTIONS {
    .text : {
        KEEP(*(.start))
        *(.text .text.* .glue_7 .glue_7t .v4_bx)
        . = ALIGN(4);
        KEEP(*(.save_marker))
        . = ALIGN(4);
    } > rom
    .rodata : {
        *(.rodata .rodata.*)
        . = ALIGN(4);
    } > rom
    __iwram_load = LOADADDR(.iwram);
    .iwram : {
        __iwram_start = .;
        *(.iwram .iwram.*)
        . = ALIGN(4);
        *(.data .data.*)
        . = ALIGN(4);
        __iwram_end = .;
    } > iwram AT > rom
    __rom_end = LOADADDR(.iwram) + SIZEOF(.iwram);
    .bss (NOLOAD) : {
        . = ALIGN(4);
        __bss_start = .;
        *(.bss .bss.* COMMON)
        . = ALIGN(4);
        __bss_end = .;
    } > iwram
    /DISCARD/ : { *(.ARM.exidx* .ARM.extab* .comment .note*) }
}

ASSERT(__bss_end <= 0x03007500, "IWRAM is too full: no room for the stacks")
