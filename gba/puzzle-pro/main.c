/* Mario's Puzzle Party Pro for the Game Boy Advance: screens, drawing, controls.
 * The rules are in rules.c and run 30 times a second; the picture is drawn 60
 * times, with the pieces half way between two ticks on every other frame. */
#include "hw.h"
#include "rules.h"
#include "assets.h"

/* Video memory: tiles in 0x0000-0xDFFF, the three maps above. */
enum {
    FACE_TILES = 0x9600, BLANK_TILE = 0xA240, FONT_TILES = 0xA280,
    MAP_SCENE = 28, MAP_FACE = 29, MAP_TEXT = 30,
    FONT_FIRST = (FONT_TILES - 0x8000) / 32,
    WORD_FIRST = FONT_FIRST + sizeof font_tiles / 32
};
enum { WHITE, YELLOW, GREY, WORDS };     /* text palettes */
enum { PAL_THWOMP = 7, PAL_DIGITS = 8, PAL_SHARDS = 9, PAL_ICONS = 8 };

static const char *const names[8] = {
    "MARIO", "LUIGI", "PEACH", "YOSHI", "WARIO", "DK", "WALUIGI", "DAISY"
};

volatile uint32_t vblanks;
static uint16_t text_map[32 * 20] __attribute__((aligned(4)));
static uint16_t oam[128 * 4] __attribute__((aligned(4)));
static int oam_n;
static unsigned keys, pressed;
static int dark;                         /* everything but the text, 0..16 */
static int fade;                         /* the whole picture, 0..16 */
static Game game;

void on_vblank(void)
{
    vblanks++;
    sound_vblank();
}

/* ---- video ----------------------------------------------------------------- */

static void copy(volatile void *to, const void *from, unsigned bytes)
{
    DMA_SRC(3) = (uint32_t)from;
    DMA_DST(3) = (uint32_t)to;
    DMA_CNT(3) = 0x84000000 | bytes / 4;
    /* It starts two cycles later: do not touch its registers before that. */
    while (DMA_CNT(3) & 0x80000000)
        ;
}

static void print(int x, int y, const char *s, int color)
{
    for (; *s; s++, x++) {
        int t = FONT_FIRST + 2 * char_index[(uint8_t)*s & 127];
        if (x < 0 || x > 29)
            continue;
        text_map[y * 32 + x] = t | color << 12;
        text_map[y * 32 + x + 32] = (t + 1) | color << 12;
    }
}

static void print_centered(int y, const char *s, int color)
{
    int n = 0;
    while (s[n])
        n++;
    print(15 - n / 2, y, s, color);
}

/* A word in the large letters: its first tile << 8 | its width, both in tiles. */
static void print_word(int y, int word)
{
    int w = word & 255, t = WORD_FIRST + (word >> 8);
    for (int i = 0; i < w; i++) {
        text_map[y * 32 + 15 - w / 2 + i] = (t + i) | WORDS << 12;
        text_map[y * 32 + 47 - w / 2 + i] = (t + i + WORD_ROW) | WORDS << 12;
    }
}

static void print_number(int x, int y, unsigned v, int width, int color)
{
    char b[8];
    b[width] = 0;
    for (int i = width - 1; i >= 0; i--) {
        b[i] = v || i == width - 1 ? '0' + v % 10 : ' ';
        v /= 10;
    }
    print(x, y, b, color);
}

static void print_number_centered(int y, unsigned v, int color)
{
    char b[8];
    int i = 7;
    b[7] = 0;
    do
        b[--i] = '0' + v % 10;
    while ((v /= 10) && i);
    print_centered(y, b + i, color);
}

static void clear_text(void)
{
    for (int i = 0; i < 32 * 20; i++)
        text_map[i] = FONT_FIRST;
}

/* size: shape << 2 | size as in the OAM attributes */
enum { O_8x8 = 0, O_16x16 = 1, O_32x32 = 2, O_16x8 = 4, O_32x16 = 6 };

static void object(int x, int y, int tile, int pal, int size, int priority)
{
    uint16_t *o = &oam[oam_n * 4];
    if (oam_n >= 128 || x <= -32 || x >= 240 || y <= -32 || y >= 160)
        return;
    o[0] = (y & 255) | (size >> 2) << 14;
    o[1] = (x & 511) | (size & 3) << 14;
    o[2] = tile | priority << 10 | pal << 12;
    oam_n++;
}

/* A framed box around lines of text, without any graphics: inside the two windows
 * only the text and the backdrop colour show. The backdrop is darkened in the inner
 * window and keeps its colour in the rim. */
static struct { uint8_t left, right, top, bottom; } box;

static void box_open(int column, int row, int end_row)
{
    box.left = column * 8 - 8;
    box.right = 240 - box.left;
    box.top = row * 8 - 8;
    box.bottom = end_row * 8 + 8;
}

static void show_box(void)
{
    if (!box.right) {
        DISPCNT &= ~0x6000;
        return;
    }
    REG16(0x40) = (box.left + 2) << 8 | (box.right - 2);
    REG16(0x44) = (box.top + 2) << 8 | (box.bottom - 2);
    REG16(0x42) = box.left << 8 | box.right;
    REG16(0x46) = box.top << 8 | box.bottom;
    REG16(0x48) = 0x21 | (fade ? 0x21 : 0x01) << 8;
    REG16(0x4A) = 0x3F;
    DISPCNT |= 0x6000;
}

/* Ends a frame: waits for VBlank and shows what has been prepared. */
static void show(void)
{
    static unsigned before;
    for (int i = oam_n; i < 128; i++)
        oam[i * 4] = 0x200;
    __asm__ volatile("swi 0x05" ::: "r0", "r1", "r2", "r3", "memory");
    copy(OAM, oam, sizeof oam);
    copy(VRAM + MAP_TEXT * 0x400, text_map, sizeof text_map);
    BLDCNT = fade ? 0xFF : 0xFA;
    BLDY = fade ? fade : dark;
    show_box();
    oam_n = 0;
    keys = ~KEYINPUT & 0x3FF;
    pressed = keys & ~before;
    before = keys;
}

static void place_face(int x, int y, int who)
{
    copy(VRAM + FACE_TILES / 2, face_tiles + who * (sizeof face_tiles / 32), sizeof face_tiles / 8);
    copy(PAL_BG + 64, face_pals + who * 64, 128);
    REG16(0x14) = -x & 511;
    REG16(0x16) = -y & 511;
}

static void load_scene(const uint32_t *tiles, unsigned size, const uint16_t *map, const uint16_t *pal)
{
    DISPCNT = 0x80;
    for (int i = 0; i < 128; i++)
        oam[i * 4] = 0x200;
    copy(OAM, oam, sizeof oam);
    copy(VRAM, tiles, size);
    copy(VRAM + MAP_SCENE * 0x400, map, 2048);
    copy(PAL_BG + 128, pal, 256);
    copy(PAL_OBJ, obj_pal, sizeof obj_pal);
    clear_text();
    copy(VRAM + MAP_TEXT * 0x400, text_map, sizeof text_map);
    dark = box.right = 0;
}

static void fade_in(void)
{
    if (DISPCNT & 0x80) {
        BLDCNT = 0xFF;
        BLDY = 16;
        fade = 16;
        DISPCNT = 0x1B40;                /* mode 0, BG0, BG1, BG3, objects in 1D */
    }
}

static void video_init(void)
{
    /* letters, their shadow, their half-tones */
    static const uint16_t text_pal[3][4] = {
        { 0, 0x7FFF, 0x1C42, 0x5AD6 }, { 0, 0x1F7F, 0x1C42, 0x1E57 }, { 0, 0x4E73, 0x1C42, 0x3DCF }
    };
    /* no DMA with a fixed source: plain halfword writes are quick enough here */
    for (int i = 0; i < 0x400; i++) {
        VRAM[MAP_FACE * 0x400 + i] = (BLANK_TILE - 0x8000) / 64;
        VRAM[MAP_SCENE * 0x400 + i] = 0;
        VRAM[MAP_TEXT * 0x400 + i] = FONT_FIRST;
    }
    for (int i = 0; i < 32; i++)
        VRAM[BLANK_TILE / 2 + i] = 0;
    for (int y = 0; y < 7; y++)
        for (int x = 0; x < 7; x++)
            VRAM[MAP_FACE * 0x400 + y * 32 + x] = (FACE_TILES - 0x8000) / 64 + y * 7 + x;
    for (int i = 0; i < 256; i++)
        PAL_BG[i] = 0;
    for (int p = 0; p < 3; p++)
        for (int i = 0; i < 4; i++)
            PAL_BG[p * 16 + i] = text_pal[p][i];
    PAL_BG[0] = 0x75C7;                  /* the rim of the box; hidden elsewhere */
    copy(PAL_BG + WORDS * 16, word_pal, sizeof word_pal);
    copy(VRAM + FONT_TILES / 2, font_tiles, sizeof font_tiles);
    copy(VRAM + (FONT_TILES + sizeof font_tiles) / 2, word_tiles, sizeof word_tiles);
    copy(VRAM + 0x8000, obj_tiles, sizeof obj_tiles);
    BGCNT(0) = 0 | 2 << 2 | MAP_TEXT << 8;
    BGCNT(1) = 1 | 2 << 2 | 0x80 | MAP_FACE << 8;
    BGCNT(3) = 3 | 0 << 2 | 0x80 | MAP_SCENE << 8;
}

/* ---- title screen ---------------------------------------------------------- */

static unsigned dice(void)
{
    static uint32_t s = 12345;
    s = s * 1664525u + 1013904223u + vblanks;
    return s >> 16;
}

static void draw_title(int mode, int face, int mark)
{
    clear_text();
    print_word(0, WORD_MARIOS);
    print_word(2, WORD_TITLE);
    print(4, 5, mode == MODE_ENDLESS ? "<  ENDLESS  >" : "< 3 MINUTES >", YELLOW);
    for (int i = 0; i < PLACES; i++) {
        const Record *r = &save.top[mode][i];
        int color = i == mark ? YELLOW : r->score ? WHITE : GREY;
        print_number(3, 7 + 2 * i, i + 1, 1, color);
        if (r->score) {
            print_number(9, 7 + 2 * i, r->score, 5, color);
            print(14, 7 + 2 * i, "pts", color);
        } else {
            print(9, 7 + 2 * i, "-----", color);
        }
    }
    int n = 0;
    while (names[face][n])
        n++;
    print(24 - (n + 1) / 2, 15, names[face], WHITE);
    print(23, 6, "^", YELLOW);
    print(23, 17, "~", YELLOW);
}

static void title(int mark)
{
    struct { int16_t x, y; uint8_t color, speed; } rain[7];
    int blink = 0, leaving = 0;

    load_scene(title_tiles, sizeof title_tiles, title_map, title_pal);
    copy(PAL_OBJ + PAL_ICONS * 16, icon_pal, sizeof icon_pal);
    place_face(TITLE_FACE_X, TITLE_FACE_Y, save.face);
    for (int i = 0; i < 7; i++) {
        rain[i].x = 146 + i * 13;
        rain[i].y = dice() % 176 - 16;
        rain[i].color = dice() % COLORS;
        rain[i].speed = 1 + (i * 5 & 1);
    }
    music_play(MUSIC_TITLE);
    fade_in();
    while (leaving < 16) {
        draw_title(save.mode, save.face, mark);
        if (leaving ? leaving & 2 : (blink++ & 63) < 44)
            print(10, 18, "PRESS START", WHITE);
        for (int i = 0; i < PLACES; i++) {
            const Record *r = &save.top[save.mode][i];
            if (r->score)
                object(46, 56 + 16 * i, T_ICON + 4 * r->face, PAL_ICONS + r->face, O_16x16, 1);
        }
        for (int i = 0; i < 7; i++) {
            if ((rain[i].y += rain[i].speed) > 160) {
                rain[i].y = -16;
                rain[i].color = dice() % COLORS;
            }
            object(rain[i].x, rain[i].y, T_BLOCK + 4 * rain[i].color, rain[i].color, O_16x16, 2);
        }
        if (leaving)
            fade = ++leaving;
        else if (fade)
            fade--;
        show();
        if (leaving)
            continue;
        if (pressed & (KEY_LEFT | KEY_RIGHT)) {
            save.mode ^= 1;
            mark = -1;
            effect_play(FX_CURSOR, 0);
        }
        if (pressed & (KEY_UP | KEY_DOWN)) {
            save.face = (save.face + (pressed & KEY_DOWN ? 1 : 7)) & 7;
            place_face(TITLE_FACE_X, TITLE_FACE_Y, save.face);
            effect_play(FX_CURSOR, 0);
        }
        if (pressed & (KEY_START | KEY_A)) {
            leaving = 1;
            effect_play(FX_DECIDE, 1);
        }
    }
}

/* ---- the game -------------------------------------------------------------- */

static struct { int16_t x, y, vx, vy; uint8_t color, life; } shards[48];
static struct { int value, x, y, left; } popup;
static int chain_shown, chain_left;

static int board_x(int x) { return BOARD_X + x; }
static int board_y(int y, int height) { return BOARD_Y + BOARD_H - y - height; }

static void draw_block(int x, int y, int color, int squashed)
{
    if (squashed)
        object(x, y, T_FLAT + 2 * color, color, O_16x8, 2);
    else
        object(x, y, T_BLOCK + 4 * color, color, O_16x16, 2);
}

static void draw_piece(const Piece *p, int x, int y)
{
    if (p->a == THWOMP) {
        object(x - 2, y - 2, T_THWOMP, PAL_THWOMP, O_32x32, 2);
    } else {
        draw_block(x, y, p->b, 0);
        draw_block(x, y + CELL, p->a, 0);
    }
}

/* late: 0 = half way to the present tick, 1 = there */
static void draw_board(const Game *g, int late)
{
    int x = late ? g->x : (g->x + g->old_x) >> 1;
    int y = late ? g->y : (g->y + g->old_y) >> 1;
    int next_x = NEXT_X - (g->next.a == THWOMP ? 14 : 7);

    if (popup.left) {
        char d[5];
        int n = 0, v = popup.value, px;
        do
            d[n++] = v % 10;
        while ((v /= 10) && n < 5);
        px = popup.x - (10 * n + 20) / 2;
        while (n--) {
            object(px, popup.y, T_DIGIT + 4 * d[n], PAL_DIGITS, O_16x16, 1);
            px += 10;
        }
        object(px + 2, popup.y, T_PTS, PAL_DIGITS, O_32x16, 1);
        if (popup.left & 1)
            popup.y--;
        popup.left--;
    }
    for (int i = 0; i < 48; i++) {
        if (!shards[i].life)
            continue;
        shards[i].life--;
        shards[i].x += shards[i].vx;
        shards[i].y += shards[i].vy;
        shards[i].vy += 10;
        object(shards[i].x >> 4, shards[i].y >> 4, T_SHARD, PAL_SHARDS + shards[i].color, O_8x8, 1);
    }

    if (g->phase == PHASE_DEAL) {
        int t = 2 * (10 - g->count) + late, wide = g->piece.a == THWOMP ? 14 : 7;
        int x0 = NEXT_X - wide, y0 = NEXT_Y - 14;
        draw_piece(&g->piece, x0 + (board_x(g->x) - x0) * t / 21,
                   y0 + (board_y(g->y, 28) - y0) * t / 21);
    } else if (g->phase == PHASE_PIECE || g->phase == PHASE_THWOMP || g->phase == PHASE_CRUSH
               || (g->phase == PHASE_FALL && g->thwomp_again && g->piece.a == THWOMP)) {
        draw_piece(&g->piece, board_x(x), board_y(y, 28));
    }
    draw_piece(&g->next, next_x, NEXT_Y - 14);

    for (int i = 0; i < g->n_fallers; i++) {
        const Faller *f = &g->fallers[i];
        int fy = late ? f->y : (f->y + f->old_y) >> 1;
        if (!f->landed)
            draw_block(board_x((f->col - 1) * CELL), board_y(fy, f->squashed ? HALF : CELL),
                       f->color, f->squashed);
    }
    for (int c = 1; c <= COLS; c++)
        for (int r = 1; r <= TOP_ROW + 1; r++)
            if (g->state[c][r] == LOWER || g->state[c][r] == SQUASHED) {
                int flat = g->state[c][r] == SQUASHED;
                draw_block(board_x((c - 1) * CELL), board_y((r - 1) * HALF, flat ? HALF : CELL),
                           g->color[c][r], flat);
            }
}

static void draw_panel(const Game *g)
{
    unsigned best = save.top[g->mode][0].score, score = g->score;
    clear_text();
    print_number(22, 1, best > score ? best : score, 5, YELLOW);
    print_number(22, 3, score, 5, WHITE);
    if (g->mode == MODE_TIMED) {
        int s = (g->time + 29) / 30;
        print(20, 8, "TIME", WHITE);
        print_number(25, 8, s / 60, 1, s <= 10 ? YELLOW : WHITE);
        print(26, 8, ":", WHITE);
        print_number(27, 8, s / 10 % 6, 1, s <= 10 ? YELLOW : WHITE);
        print_number(28, 8, s % 10, 1, s <= 10 ? YELLOW : WHITE);
    } else {
        print(20, 8, "LEVEL", WHITE);
        print_number(26, 8, g->level, 2, WHITE);
    }
    if (chain_left) {
        chain_left--;
        print(1, 10, "CHAIN", YELLOW);
        print_number(7, 10, chain_shown, 1, YELLOW);
    }
}

static void react(const Game *g)
{
    for (int i = 0; i < g->n_gone; i++) {
        const Gone *q = &g->gone[i];
        int x = board_x((q->col - 1) * CELL), y = board_y((q->row - 1) * HALF, CELL), k = 0;
        for (int s = 0; s < 48 && k < 3; s++) {
            if (shards[s].life)
                continue;
            shards[s].x = (x + (k & 1) * 7) << 4;
            shards[s].y = (y + (k >> 1) * 7) << 4;
            shards[s].vx = (int)(dice() % 49) - 24;
            shards[s].vy = -(int)(dice() % 40) - 16;
            shards[s].color = q->color;
            shards[s].life = 24;
            k++;
        }
    }
    if (g->events & EV_CLEAR) {
        const Gone *q = &g->gone[0];
        popup.value = g->chain_gain;
        popup.x = board_x((q->col - 1) * CELL + 7);
        popup.y = board_y((q->row - 1) * HALF, CELL) - 4;
        popup.left = 45;
        if (popup.y < 4)
            popup.y = 4;
        if (g->chain > 1) {
            chain_shown = g->chain < 9 ? g->chain : 9;
            chain_left = 75;
        }
        effect_play(FX_CLEAR0 + (g->chain < 5 ? g->chain - 1 : 4), 3);
    }
    if (g->events & EV_GARBAGE)
        effect_play(FX_GARBAGE, 4);
    else if (g->events & EV_CRUSH)
        effect_play(FX_CRUSH, 2);
    else if (g->events & EV_THWOMP)
        effect_play(FX_THWOMP, 2);
    else if (g->events & EV_LAND)
        effect_play(g->phase == PHASE_FALL && g->n_fallers ? FX_GARBAGE_LAND : FX_PLACE, 1);
}

/* One step to the side per press, then repeated while the key stays down. */
static unsigned side_steps(void)
{
    static int wait, pending;
    unsigned out = 0;
    int side = keys & KEY_LEFT ? IN_LEFT : keys & KEY_RIGHT ? IN_RIGHT : 0;
    if (pressed & KEY_LEFT || pressed & KEY_RIGHT) {
        pending = pressed & KEY_LEFT ? IN_LEFT : IN_RIGHT;
        wait = 16;
    } else if (side && wait && !--wait) {
        wait = 1;
        out = side;
    }
    if (!side && !pending)
        wait = 0;
    out |= pending;
    if (game.events & EV_MOVE)
        pending = 0;
    return out;
}

static int paused_menu(void)
{
    music_pause(1);
    dark = 9;
    box_open(8, 6, 14);
    for (;;) {
        clear_text();
        print_word(6, WORD_PAUSE);
        print_centered(9, "START  GO ON", WHITE);
        print_centered(12, "SELECT QUIT ", WHITE);
        show();
        if (pressed & (KEY_START | KEY_SELECT)) {
            int quit = pressed & KEY_SELECT;
            dark = box.right = 0;
            if (!quit)
                music_pause(0);
            return quit;
        }
    }
}

/* Returns the place in the list, or -1. */
static int result(int quit)
{
    int counts = game.mode == MODE_ENDLESS || (!game.lost && !quit);
    int place = counts ? save_enter(game.mode, game.score, save.face) : -1;
    int frames = 0;

    save_store();
    music_play(place >= 0 ? MUSIC_RECORD : MUSIC_OVER);
    box_open(4, 4, 17);
    dark = 9;
    while (frames < 40 || !(pressed & (KEY_A | KEY_START))) {
        clear_text();
        draw_board(&game, 1);
        print_word(4, game.lost || quit ? WORD_GAME_OVER : WORD_TIME_UP);
        print_centered(7, "SCORE", WHITE);
        print_number_centered(9, game.score, WHITE);
        if (place >= 0) {
            if (frames & 16)
                print_word(12, place ? WORD_TOP_5 : WORD_NEW_RECORD);
        } else if (!counts) {
            print_centered(12, "ONLY FULL ROUNDS COUNT", WHITE);
        }
        if (frames > 40)
            print_centered(15, "PRESS A", WHITE);
        frames++;
        show();
    }
    effect_play(FX_DECIDE, 9);
    return place;
}

static int play(void)
{
    unsigned taps = 0, held = 0;
    int late = 0, quit = 0;

    load_scene(game_tiles, sizeof game_tiles, game_map, game_pal);
    place_face(FACE_X, FACE_Y, save.face);
    game_start(&game, save.mode, vblanks * 2654435769u);
    for (int i = 0; i < 48; i++)
        shards[i].life = 0;
    popup.left = chain_left = 0;
    music_play(MUSIC_PUZZLE);
    fade_in();
    while (game.phase != PHASE_OVER) {
        /* keys of two frames count for one tick */
        if (pressed & (KEY_A | KEY_B))
            taps |= IN_ROTATE;
        if (pressed & (KEY_UP | KEY_R))
            taps |= IN_DROP;
        held |= side_steps();
        if (keys & KEY_DOWN)
            held |= IN_DOWN;
        if (!late) {
            game_tick(&game, held, taps);
            taps = held = 0;
            react(&game);
        }
        draw_panel(&game);
        draw_board(&game, late);
        late ^= 1;
        if (fade)
            fade--;
        show();
        if (pressed & KEY_START && !fade && (quit = paused_menu()))
            break;
    }
    fade = 0;
    if (!quit) {
        music_play(MUSIC_NONE);
        effect_play(FX_LOSE, 9);
        for (int i = 0; i < 50; i++) {
            draw_panel(&game);
            draw_board(&game, 1);
            show();
        }
    }
    quit = result(quit);
    for (fade = 1; fade < 16; fade++) {
        clear_text();
        draw_board(&game, 1);
        show();
    }
    return quit;
}

int main(void)
{
    extern void irq_entry(void);
    int mark = -1;

    cartbus_setup(!(KEYINPUT & KEY_SELECT));
    IRQ_HANDLER = (uint32_t)irq_entry;
    DISPSTAT = 8;
    IE = 1;
    IME = 1;
    save_load();
    video_init();
    sound_init();
    for (;;) {
        title(mark);
        mark = play();
    }
}
