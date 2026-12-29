/* A few plain functions around libmgba for test_gba.py. */
#include <mgba/flags.h>
#include <mgba/core/blip_buf.h>
#include <mgba/core/core.h>
#include <mgba/core/log.h>
#include <mgba/core/interface.h>
#include <mgba/gba/interface.h>
#include <mgba/internal/arm/arm.h>
#include <mgba/internal/arm/isa-inlines.h>
#include <mgba/internal/gba/gba.h>
#include <mgba-util/vfs.h>
#include <stdlib.h>
#include <string.h>

static void on_log(struct mLogger *l, int category, enum mLogLevel level, const char *format, va_list args)
{
    (void)l; (void)category;
    static int shown;
    if (shown < 10 && level & (mLOG_FATAL | mLOG_ERROR | mLOG_GAME_ERROR)) {
        shown++;
        fprintf(stderr, "mgba: ");
        vfprintf(stderr, format, args);
        fputc('\n', stderr);
    }
}

static struct mLogger logger = { .log = on_log };
static uint32_t video[240 * 160];

struct mCore *gba_open(const char *rom, const char *sav)
{
    struct mCore *c = mCoreFind(rom);
    mLogSetDefaultLogger(&logger);
    if (!c || !c->init(c))
        return NULL;
    mCoreInitConfig(c, NULL);
    c->setVideoBuffer(c, (void *)video, 240);
    c->setAudioBufferSize(c, 2048);
    if (!mCoreLoadFile(c, rom))
        return NULL;
    if (sav)
        c->loadSave(c, VFileOpen(sav, O_CREAT | O_RDWR));
    c->reset(c);
    return c;
}

void gba_close(struct mCore *c)
{
    mCoreConfigDeinit(&c->config);
    c->deinit(c);
}

void gba_run(struct mCore *c, int frames, int keys)
{
    c->setKeys(c, keys);
    while (frames--)
        c->runFrame(c);
}

const uint32_t *gba_video(void) { return video; }
uint32_t gba_r32(struct mCore *c, uint32_t a) { return c->busRead32(c, a); }
uint32_t gba_r16(struct mCore *c, uint32_t a) { return c->busRead16(c, a); }
uint32_t gba_r8(struct mCore *c, uint32_t a) { return c->busRead8(c, a); }
void gba_w32(struct mCore *c, uint32_t a, uint32_t v) { c->busWrite32(c, a, v); }
void gba_w8(struct mCore *c, uint32_t a, uint32_t v) { c->busWrite8(c, a, v); }
int gba_audio(struct mCore *c, int16_t *out, int max)
{
    struct blip_t *l = c->getAudioChannel(c, 0), *r = c->getAudioChannel(c, 1);
    int n = blip_samples_avail(l);
    if (n > max)
        n = max;
    blip_read_samples(l, out, n, 1);
    blip_read_samples(r, out + 1, n, 1);
    return n;
}
void gba_audio_rate(struct mCore *c, double rate)
{
    blip_set_rates(c->getAudioChannel(c, 0), c->frequency(c), rate);
    blip_set_rates(c->getAudioChannel(c, 1), c->frequency(c), rate);
}

/* Starts the program again without a reset, as the menu of a flash cart does. */
void gba_restart_dirty(struct mCore *c)
{
    struct ARMCore *cpu = c->cpu;
    ARMSetPrivilegeMode(cpu, MODE_SYSTEM);
    cpu->cpsr.t = 0;
    cpu->cpsr.i = 1;                     /* its own handler is about to be gone */
    cpu->executionMode = MODE_ARM;
    cpu->gprs[ARM_PC] = 0x08000000;
    cpu->memory.setActiveRegion(cpu, cpu->gprs[ARM_PC]);
    ARMWritePC(cpu);
}
uint32_t gba_pc(struct mCore *c) { return ((struct ARMCore *)c->cpu)->gprs[15]; }
