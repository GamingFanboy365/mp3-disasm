/* Two channels of 8-bit samples straight from ROM: DMA1 and FIFO A play the
 * music, DMA2 and FIFO B one effect at a time. Timer 0 gives 304 samples per
 * video frame exactly, so counting frames is enough to know where the end is. */
#include "hw.h"
#include "assets.h"

enum { PER_FRAME = 304 };
#define DMA_FIFO 0xB6400000u             /* on, FIFO timing, 32 bits, repeat */

static volatile struct {
    const int8_t *data;
    int frames, loop, at, playing, begin;
} music;

static volatile struct { int left, priority; } effect;

static void start(int dma, const int8_t *from)
{
    DMA_CNT(dma) = 0;
    DMA_SRC(dma) = (uint32_t)from;
    DMA_DST(dma) = dma == 1 ? 0x040000A0 : 0x040000A4;
    DMA_CNT(dma) = DMA_FIFO;
}

void sound_init(void)
{
    SOUNDCNT_X = 0x80;
    SOUNDCNT_L = 0;
    SOUNDCNT_H = 0xBB0C;                 /* both FIFOs: full volume, both sides, reset */
    SOUNDBIAS = 0x4200;
    TIMER0 = 0;
    TIMER0 = 0x800000 | (65536 - 924);
}

/* The FIFO still holds the last samples when the music jumps back to its loop, so
 * the DMA has to go on behind the ones after the jump. How many there are is only
 * certain in the middle between two refills, 16 samples apart: a few lines after
 * the start of VBlank, where songs are started too. */
enum { READ_AHEAD = 32, MIDDLE = 166 };

static void wait_for_middle(void)
{
    while (VCOUNT >= 160 && VCOUNT < MIDDLE)
        ;
}

void sound_vblank(void)
{
    if (music.begin) {
        wait_for_middle();
        SOUNDCNT_H |= 0x0800;            /* empties the FIFO */
        start(1, music.data + music.at * PER_FRAME);
        music.begin = 0;
        music.playing = 1;
    } else if (music.playing && ++music.at >= music.frames) {
        if (music.loop < 0) {
            DMA_CNT(1) = 0;
            music.playing = 0;
        } else {
            music.at = music.loop;
            wait_for_middle();
            start(1, music.data + music.at * PER_FRAME + READ_AHEAD);
        }
    }
    if (effect.left && !--effect.left)
        DMA_CNT(2) = 0;
}

void music_play(int which)
{
    static const struct { const int8_t *data; int frames, loop; } songs[] = {
        { 0, 0, 0 },
        { song_title, SONG_TITLE_FRAMES, SONG_TITLE_LOOP },
        { song_puzzle, SONG_PUZZLE_FRAMES, SONG_PUZZLE_LOOP },
        { song_record, SONG_RECORD_FRAMES, SONG_RECORD_LOOP },
        { song_over, SONG_OVER_FRAMES, SONG_OVER_LOOP },
    };
    IE = 0;
    DMA_CNT(1) = 0;
    SOUNDCNT_H |= 0x0800;
    music.data = songs[which].data;
    music.frames = songs[which].frames;
    music.loop = songs[which].loop;
    music.at = 0;
    music.playing = 0;
    music.begin = which != MUSIC_NONE;
    IE = 1;
}

void music_pause(int paused)
{
    IE = 0;
    if (paused) {
        DMA_CNT(1) = 0;
        SOUNDCNT_H |= 0x0800;
        music.playing = music.begin = 0;
    } else if (music.data) {
        music.begin = 1;
    }
    IE = 1;
}

void effect_play(int which, int priority)
{
    if (effect.left && priority < effect.priority)
        return;
    IE = 0;
    DMA_CNT(2) = 0;
    SOUNDCNT_H |= 0x8000;
    effect.priority = priority;
    effect.left = effect_table[2 * which + 1];
    start(2, effects + effect_table[2 * which]);
    IE = 1;
}
