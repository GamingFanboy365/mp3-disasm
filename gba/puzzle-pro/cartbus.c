/* Cartridge speed. Many flash carts cannot keep up with the timing that retail
 * games use, so it is tried out first, from code in IWRAM (HARDWARE.md, part 3). */
#include "hw.h"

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
