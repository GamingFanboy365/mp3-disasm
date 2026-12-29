/* The few hardware registers that the game uses, and the shared interface. */
#ifndef HW_H
#define HW_H

#include <stdint.h>

#define REG16(a) (*(volatile uint16_t *)(0x04000000 + (a)))
#define REG32(a) (*(volatile uint32_t *)(0x04000000 + (a)))
#define DISPCNT REG16(0x00)
#define DISPSTAT REG16(0x04)
#define VCOUNT REG16(0x06)
#define BGCNT(n) REG16(0x08 + 2 * (n))
#define BLDCNT REG16(0x50)
#define BLDY REG16(0x54)
#define SOUNDCNT_L REG16(0x80)
#define SOUNDCNT_H REG16(0x82)
#define SOUNDCNT_X REG16(0x84)
#define SOUNDBIAS REG16(0x88)
#define DMA_SRC(n) REG32(0xB0 + 12 * (n))
#define DMA_DST(n) REG32(0xB4 + 12 * (n))
#define DMA_CNT(n) REG32(0xB8 + 12 * (n))
#define TIMER0 REG32(0x100)
#define KEYINPUT REG16(0x130)
#define IE REG16(0x200)
#define WAITCNT REG16(0x204)
#define IME REG32(0x208)
#define IRQ_HANDLER (*(volatile uint32_t *)0x03007FFC)

#define VRAM ((volatile uint16_t *)0x06000000)
#define PAL_BG ((volatile uint16_t *)0x05000000)
#define PAL_OBJ ((volatile uint16_t *)0x05000200)
#define OAM ((volatile uint32_t *)0x07000000)
#define SRAM ((volatile uint8_t *)0x0E000000)

enum { KEY_A = 1, KEY_B = 2, KEY_SELECT = 4, KEY_START = 8, KEY_RIGHT = 16, KEY_LEFT = 32,
       KEY_UP = 64, KEY_DOWN = 128, KEY_R = 256, KEY_L = 512 };

#define IWRAM_CODE __attribute__((section(".iwram"), target("arm"), noinline, long_call))

/* cartbus.c */
void cartbus_setup(int force_safe);
void exit_to_loader(void) __attribute__((noreturn));

/* sound.c */
enum { MUSIC_NONE, MUSIC_TITLE, MUSIC_PUZZLE, MUSIC_RECORD, MUSIC_OVER };
void sound_init(void);
void sound_vblank(void);                 /* from the interrupt handler */
void music_play(int which);
void music_pause(int paused);
void effect_play(int which, int priority);

/* save.c */
enum { PLACES = 5 };
typedef struct { uint32_t score; uint8_t face; } Record;
typedef struct {
    Record top[2][PLACES];               /* [mode][place] */
    uint8_t face, mode;                  /* last choice on the title screen */
} Save;
extern Save save;
void save_load(void);
void save_store(void);
int save_enter(int mode, uint32_t score, int face);      /* place 0..4 or -1 */

extern volatile uint32_t vblanks;

#endif
