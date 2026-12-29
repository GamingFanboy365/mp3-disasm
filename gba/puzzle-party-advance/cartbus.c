/* Cartridge speed, and the way back to the menu of an EZ-Flash. Many flash carts cannot keep up with the timing that retail
 * games use, so it is tried out first, from code in IWRAM (HARDWARE.md, part 3). */
#include "hw.h"

#define CART16(a) (*(volatile uint16_t *)(a))

enum { SAFE = 0x0003, FAST = 0x4317 };   /* both: 8 cycles for SRAM */

static IWRAM_CODE uint32_t checksum(const volatile uint32_t *p, const volatile uint32_t *end)
{
    uint32_t a = 0;
    for (; p < end; p++)
        a = (a << 1 | a >> 31) ^ *p;
    return a;
}

/* In IWRAM, so that nothing is fetched from ROM until the timing is settled. */
IWRAM_CODE void cartbus_setup(int force_safe)
{
    const uint32_t *rom = (const uint32_t *)0x08000000;
    const uint32_t *end = rom + 0x4000;  /* the first 64 KB: header and program */
    uint32_t good;
    int ok = !force_safe;

    WAITCNT = SAFE;
    good = checksum(rom, end);
    for (int i = 0; ok && i < 4; i++) {
        uint32_t now;
        WAITCNT = FAST;
        now = checksum(rom, end);
#ifdef CART_TIMING_TEST_FAIL
        now ^= 1;
#endif
        WAITCNT = SAFE;
        ok = now == good;
    }
    if (ok)
        WAITCNT = FAST;
}

#ifndef NO_RETURN_TO_MENU
/* Back to the menu of an EZ-Flash IV or Omega (HARDWARE.md, part 9). The writes
 * unlock its page register and choose the loader's page. From then on the game is
 * no longer there, so this must run from IWRAM and use nothing that is in ROM. On
 * other cartridges the writes do nothing and the game starts anew. */
IWRAM_CODE void exit_to_loader(void)
{
    IME = 0;
    IE = 0;
    for (int i = 0; i < 4; i++)
        REG16(0xBA + 12 * i) = 0;        /* DMA off */
    TIMER0 = 0;
    SOUNDCNT_X = 0;
    WAITCNT = 0;
    CART16(0x09FE0000) = 0xD200;
    CART16(0x08000000) = 0x1500;
    CART16(0x08020000) = 0xD200;
    CART16(0x08040000) = 0x1500;
    CART16(0x09880000) = 0x8000;
    CART16(0x09FC0000) = 0x1500;
    *(volatile uint16_t *)0x03007FFA = 0;    /* start from the cartridge, not from EWRAM */
    __asm__ volatile("mov r0, #0xFD\n\t"     /* clear all but IWRAM, which holds this */
                     "swi 0x010000\n\t"
                     "swi 0x000000" ::: "r0", "r1", "r2", "r3", "memory");
    __builtin_unreachable();
}
#endif
