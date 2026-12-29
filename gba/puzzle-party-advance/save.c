/* The records in battery-backed SRAM: two copies, each with a checksum, so that
 * one survives if the power goes while the other is written. SRAM has an 8-bit
 * bus: every access here is one byte wide. */
#include "hw.h"

Save save;

enum { MAGIC = 0x50, VERSION = 2, COPY_SPACE = 128 };
enum { LISTS = sizeof save.top / sizeof save.top[0], LIST = PLACES * 4 };
enum { SIZE = 4 + 2 + LISTS * LIST };
_Static_assert((int)SIZE <= (int)COPY_SPACE, "the two copies overlap");

/* Flash carts look for this text to choose the kind of save memory. */
__attribute__((section(".save_marker"), aligned(4), used))
const char save_marker[12] = "SRAM_V113";

static void pack(uint8_t *b)
{
    uint8_t *p = b + 4;
    uint16_t sum = 0x1234;
    b[0] = MAGIC;
    b[1] = VERSION;
    *p++ = save.face;
    *p++ = save.mode;
    for (int m = 0; m < LISTS; m++)
        for (int i = 0; i < PLACES; i++) {
            const Record *r = &save.top[m][i];
            *p++ = r->score;
            *p++ = r->score >> 8;
            *p++ = r->score >> 16;
            *p++ = r->face;
        }
    for (int i = 4; i < SIZE; i++)
        sum = (sum << 1 | sum >> 15) ^ b[i];
    b[2] = sum;
    b[3] = sum >> 8;
}

/* Version 1 had two lists. They come first in version 2, so both are read here. */
static int unpack(const uint8_t *b)
{
    const uint8_t *p = b + 4;
    uint16_t sum = 0x1234;
    int lists = b[1] == 1 ? 2 : LISTS;
    if (b[0] != MAGIC || b[1] < 1 || b[1] > VERSION)
        return 0;
    for (int i = 0; i < 2 + lists * LIST; i++)
        sum = (sum << 1 | sum >> 15) ^ p[i];
    if (b[2] != (sum & 255) || b[3] != sum >> 8)
        return 0;
    save = (Save){ 0 };
    save.face = *p++ & 7;
    save.mode = *p++;
    if (save.mode >= lists)
        save.mode = 0;
    for (int m = 0; m < lists; m++)
        for (int i = 0; i < PLACES; i++) {
            Record *r = &save.top[m][i];
            r->score = p[0] | p[1] << 8 | p[2] << 16;
            if (r->score > 99999)
                r->score = 0;
            r->face = p[3] & 7;
            p += 4;
        }
    return 1;
}

void save_load(void)
{
    uint8_t b[SIZE];
    for (int copy = 0; copy < 2; copy++) {
        for (int i = 0; i < SIZE; i++)
            b[i] = SRAM[copy * COPY_SPACE + i];
        if (unpack(b))
            return;
    }
    save = (Save){ 0 };
}

void save_store(void)
{
    uint8_t b[SIZE];
    pack(b);
    for (int copy = 0; copy < 2; copy++)
        for (int i = 0; i < SIZE; i++)
            SRAM[copy * COPY_SPACE + i] = b[i];
}

int save_enter(int mode, uint32_t score, int face)
{
    Record *top = save.top[mode];
    int place = 0;
    if (!score)
        return -1;
    while (place < PLACES && top[place].score >= score)
        place++;
    if (place == PLACES)
        return -1;
    for (int i = PLACES - 1; i > place; i--)
        top[i] = top[i - 1];
    top[place] = (Record){ score, face };
    return place;
}
