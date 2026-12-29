/* See rules.h. */
#include "rules.h"

static uint32_t rnd(Game *g)
{
    g->seed = g->seed * 1664525u + 1013904223u;
    return g->seed >> 16;
}

static void clear_cell(Game *g, int c, int r)
{
    g->state[c][r] = EMPTY;
    g->color[c][r] = -1;
}

static void put(Game *g, int c, int r, int color, int squashed)
{
    g->state[c][r] = squashed ? SQUASHED : LOWER;
    g->color[c][r] = color;
    if (!squashed) {
        g->state[c][r + 1] = UPPER;
        g->color[c][r + 1] = color;
    }
}

int column_height(const Game *g, int c)
{
    int r = 1;
    while (r < ROWS && g->state[c][r] != EMPTY)
        r++;
    return r;
}

static int count_whole(const Game *g, int c)
{
    int n = 0;
    for (int r = 1; r < ROWS && g->state[c][r] != EMPTY; r++)
        n += g->state[c][r] == LOWER;
    return n;
}

static int count_blocks(const Game *g, int c)
{
    int n = 0;
    for (int r = 1; r < ROWS && g->state[c][r] != EMPTY; r++)
        n += g->state[c][r] == LOWER || g->state[c][r] == SQUASHED;
    return n;
}

enum { SLOW = 2, HELD = 7, DROP = 14 };     /* pixels per tick */

/* The fall of a piece that is left alone. On the N64 it never gets faster. In the
 * speed mode it gains half a pixel per level, up to 6 pixels at level 9. */
static int own_speed(const Game *g)
{
    int more = g->mode == MODE_SPEED ? g->level - 1 : 0;
    if (more > 8)
        more = 8;
    return SLOW + ((more + (g->ticks & 1)) >> 1);
}

/* ---- pieces ---------------------------------------------------------------- */

static Piece new_piece(Game *g)
{
    Piece p;
    if (g->cleared >= 10) {
        p.a = p.b = THWOMP;
        return p;
    }
    p.a = rnd(g) % COLORS;
    do
        p.b = rnd(g) % COLORS;
    while (p.b == p.a);
    return p;
}

static int has_room(const Game *g, int c)
{
    for (int r = 17; r < 21; r++)
        if (g->state[c][r] != EMPTY)
            return 0;
    return 1;
}

static void deal(Game *g)
{
    static const uint8_t order[] = { 2, 3, 1, 4 };
    int col = 2, y = 16 * HALF, i;

    if (g->next.a == THWOMP) {
        int a = 0, b = 0;
        g->cleared = 0;
        while (a < 4 && g->state[2][17 + a] != EMPTY)
            a++;
        while (b < 4 && g->state[3][17 + b] != EMPTY)
            b++;
        y += HALF * (a > b ? a : b);
    } else {
        for (i = 0; i < 4 && !has_room(g, order[i]); i++)
            ;
        if (i == 4) {
            g->phase = PHASE_OVER;
            g->lost = 1;
            g->events |= EV_OVER;
            return;
        }
        col = order[i];
    }
    g->piece = g->next;
    g->next = new_piece(g);
    g->x = g->old_x = g->goal_x = (col - 1) * CELL;
    g->y = g->old_y = y;
    g->dir = g->dropping = g->grounded = g->thwomp_again = 0;
    g->phase = PHASE_DEAL;
    g->count = 10;
    g->events |= EV_DEAL;
}

/* ---- clearing -------------------------------------------------------------- */

static uint8_t list_c[90], list_r[90];
static int list_n;

static int listed(int c, int r)
{
    for (int i = 0; i < list_n; i++)
        if (list_c[i] == c && list_r[i] == r)
            return 1;
    return 0;
}

static int size_at(const Game *g, int c, int r)
{
    return g->state[c][r] == LOWER ? 2 : 1;
}

/* Collects the group of one colour; a loop with a work list, not recursion. */
static void collect(Game *g, int c, int r)
{
    int color = g->color[c][r];
    list_n = 1;
    list_c[0] = c;
    list_r[0] = r;
    if (color == GARBAGE)
        return;
    for (int i = 0; i < list_n; i++) {
        int c0 = list_c[i], r0 = list_r[i], h = size_at(g, c0, r0);
        for (int k = 0; k < 2 * h + 2; k++) {
            int c1 = c0, r1;
            if (k < 2 * h) {
                c1 += k & 1 ? 1 : -1;
                r1 = r0 + (k >> 1);
            } else {
                r1 = k & 1 ? r0 + h : r0 - 1;
            }
            if (r1 >= ROWS || g->state[c1][r1] == EMPTY || g->state[c1][r1] == WALL
                    || g->color[c1][r1] != color)
                continue;
            if (g->state[c1][r1] == UPPER)
                r1--;
            if (list_n < 90 && !listed(c1, r1)) {
                list_c[list_n] = c1;
                list_r[list_n++] = r1;
            }
        }
    }
}

static void remove_block(Game *g, int c, int r)
{
    if (g->state[c][r] == UPPER)
        r--;
    if (g->n_gone < 80)
        g->gone[g->n_gone++] = (Gone){ c, r, g->color[c][r] };
    if (g->color[c][r] != GARBAGE)
        g->cleared++;
    if (g->state[c][r] == LOWER)
        clear_cell(g, c, r + 1);
    clear_cell(g, c, r);
}

static void remove_garbage_beside(Game *g, int c, int r, int h)
{
    for (int i = 0; i < h; i++) {
        if (g->color[c - 1][r + i] == GARBAGE)
            remove_block(g, c - 1, r + i);
        if (g->color[c + 1][r + i] == GARBAGE)
            remove_block(g, c + 1, r + i);
    }
    if (g->color[c][r - 1] == GARBAGE)
        remove_block(g, c, r - 1);
    if (r + h < ROWS && g->color[c][r + h] == GARBAGE)
        remove_block(g, c, r + h);
}

/* Clears every group of two or more. */
static int clear_groups(Game *g)
{
    int gain = 0;
    for (int c = 1; c <= COLS; c++)
        for (int r = 1; r < ROWS; r++) {
            if (g->state[c][r] != LOWER && g->state[c][r] != SQUASHED)
                continue;
            collect(g, c, r);
            if (list_n < 2)
                continue;
            for (int i = 0; i < list_n; i++) {
                int h = size_at(g, list_c[i], list_r[i]);
                remove_block(g, list_c[i], list_r[i]);
                remove_garbage_beside(g, list_c[i], list_r[i], h);
                gain += 1 + g->chain;
            }
        }
    if (!gain)
        return 0;
    g->chain++;
    g->chain_gain = gain;
    g->score += gain;
    if (g->score > 99999)
        g->score = 99999;
    g->events |= EV_CLEAR;
    return 1;
}

/* ---- falling --------------------------------------------------------------- */

static void add_faller(Game *g, int c, int y, int target_row, int color, int squashed, int loud)
{
    if (g->n_fallers < MAX_FALLERS)
        g->fallers[g->n_fallers++] = (Faller){ color, c, squashed, 0, y, y,
                                               (target_row - 1) * HALF, 2, loud };
}

/* Lifts everything above a gap off the board and lets it fall. */
static int loosen(Game *g)
{
    g->n_fallers = 0;
    for (int c = 1; c <= COLS; c++) {
        int target = column_height(g, c);
        for (int r = target; r < ROWS; r++) {
            int s = g->state[c][r], color = g->color[c][r];
            if (s != LOWER && s != SQUASHED)
                continue;
            add_faller(g, c, (r - 1) * HALF, target, color, s == SQUASHED, 0);
            target += s == LOWER ? 2 : 1;
            if (s == LOWER)
                clear_cell(g, c, r + 1);
            clear_cell(g, c, r);
        }
    }
    return g->n_fallers;
}

static int fall(Game *g)
{
    int moving = 0;
    for (int i = 0; i < g->n_fallers; i++) {
        Faller *f = &g->fallers[i];
        f->old_y = f->y;
        if (f->landed)
            continue;
        f->y -= f->speed >> 1;
        if (f->speed < 12)
            f->speed++;
        if (f->y <= f->target) {
            int row = f->target / HALF + 1;
            f->y = f->target;
            f->landed = 1;
            if (f->loud)
                g->events |= EV_LAND;
            put(g, f->col, row, f->color, f->squashed);
            if (row >= TOP_ROW + f->squashed)       /* sticks out: breaks */
                remove_block(g, f->col, row);
        }
        moving = 1;
    }
    if (!moving)
        g->n_fallers = 0;
    return moving;
}

/* One garbage block per column, then a second layer and a third.
 * Returns 0 if there is no room at all. */
static int drop_garbage(Game *g, int n)
{
    int room[COLS + 1], height[COLS + 1];
    for (int c = 1; c <= COLS; c++) {
        height[c] = column_height(g, c);
        room[c] = 21 - height[c];
    }
    g->n_fallers = 0;
    for (int layer = 0; layer < 3 && n; layer++) {
        int open[COLS], k = 0;
        for (int c = 1; c <= COLS; c++)
            if (room[c] >= 2)
                open[k++] = c;
        if (!k)
            return layer > 0;
        while (k && n) {
            int i = rnd(g) % k, c = open[i];
            add_faller(g, c, (28 + 2 * layer) * HALF, height[c], GARBAGE, 0, 1);
            height[c] += 2;
            room[c] -= 2;
            open[i] = open[--k];
            n--;
        }
    }
    g->events |= EV_GARBAGE;
    return 1;
}

/* ---- the course of a turn -------------------------------------------------- */

static void next_turn(Game *g)
{
    g->chain = 0;
    if (g->score >= g->level * 100) {
        int n = ++g->level + 3;
        if (n > 9)
            n = 9;
        if (!drop_garbage(g, n - 1)) {
            g->phase = PHASE_OVER;
            g->lost = 1;
            g->events |= EV_OVER;
            return;
        }
        g->phase = PHASE_FALL;
        g->after_fall = 1;               /* garbage does not start a clear */
        return;
    }
    deal(g);
}

/* Clears, drops and clears again until the board is at rest. */
static void resolve(Game *g)
{
    if (clear_groups(g)) {
        loosen(g);
        g->after_fall = 0;
        g->phase = PHASE_FALL;
        return;
    }
    if (g->piece.a == THWOMP && g->thwomp_again) {
        g->phase = PHASE_THWOMP;         /* it cleared something: it goes on */
        return;
    }
    next_turn(g);
}

static int blocked(const Game *g, int col, int y, int wide)
{
    int r = y >= 0 ? y / HALF + 1 : 0;
    return g->state[col][r] != EMPTY || (wide && g->state[col + 1][r] != EMPTY);
}

/* Returns 1 if something is in the way. */
static int move_down(Game *g, int dy, int wide)
{
    int from = g->x / CELL + 1, to = g->goal_x / CELL + 1;
    if (g->dir < 0)
        from = to + 1;
    else if (g->dir > 0)
        to = from + 1;
    while (dy > 0) {
        int step = dy > HALF ? HALF : dy, y = g->y - step;
        if (blocked(g, from, y, wide) || blocked(g, to, y, wide)) {
            g->y = g->y / HALF * HALF;
            return 1;
        }
        g->y = y;
        dy -= step;
    }
    return 0;
}

static void steer(Game *g, unsigned held, int wide)
{
    if (!g->dir && !g->dropping && !(held & IN_DOWN)) {
        int c = g->x / CELL + 1, d = 0;
        if (held & IN_LEFT)
            d = -1;
        else if (held & IN_RIGHT)
            d = 1;
        if (d && !blocked(g, d > 0 && wide ? c + 2 : c + d, g->y, 0)) {
            g->dir = d;
            g->goal_x = g->x + d * CELL;
            g->events |= EV_MOVE;
        }
    }
    if (g->dir) {
        g->x += 5 * g->dir;
        if ((g->x - g->goal_x) * g->dir >= 0) {
            g->x = g->goal_x;
            g->dir = 0;
        }
    }
}

static void piece_tick(Game *g, unsigned held, unsigned pressed)
{
    int speed = g->dropping ? DROP : held & IN_DOWN ? HELD : own_speed(g);

    if (pressed & IN_ROTATE && !g->dropping) {
        int8_t t = g->piece.a;
        g->piece.a = g->piece.b;
        g->piece.b = t;
        g->events |= EV_ROTATE;
    }
    if (move_down(g, speed, 0) && !g->dir) {
        if (g->dropping || held & IN_DOWN || g->grounded++ >= 6) {
            int c = g->x / CELL + 1, r = g->y / HALF + 1;
            put(g, c, r, g->piece.a, 0);
            put(g, c, r + 2, g->piece.b, 0);
            g->events |= EV_LAND;
            resolve(g);
            return;
        }
    }
    steer(g, held, 0);
    if (pressed & IN_DROP)
        g->dropping = 1;
}

/* ---- Thwomp ---------------------------------------------------------------- */

/* Picks the next column to squash; returns 0 when both are done. */
static int choose_crush(Game *g)
{
    int c = g->x / CELL + 1;
    int right = count_blocks(g, c + 1) >= count_blocks(g, c);
    int a = column_height(g, c), b = column_height(g, c + 1);
    if (!count_whole(g, c + right) && !(right ? b < a : a < b))
        return 0;
    g->crush_a = a >= b && count_whole(g, c);
    g->crush_b = b >= a && count_whole(g, c + 1);
    if (!g->crush_a && !g->crush_b)
        return 0;
    g->squash = 0;
    g->events |= EV_CRUSH;
    return 1;
}

static void squash_lowest(Game *g, int c)
{
    int r = 1;
    while (g->state[c][r] != LOWER)
        r++;
    g->state[c][r++] = SQUASHED;
    for (; r < ROWS - 1; r++) {
        g->state[c][r] = g->state[c][r + 1];
        g->color[c][r] = g->color[c][r + 1];
    }
    clear_cell(g, c, ROWS - 1);
}

static void rest_on_columns(Game *g)
{
    int c = g->x / CELL + 1, a = column_height(g, c), b = column_height(g, c + 1);
    g->y = ((a > b ? a : b) - 1) * HALF;
}

static void after_crush(Game *g)
{
    g->piece.a = THWOMP;
    g->thwomp_again = 1;                 /* resolve() comes back here if it cleared */
    if (!clear_groups(g)) {
        g->thwomp_again = 0;
        g->piece.a = -1;
        next_turn(g);
        return;
    }
    loosen(g);
    g->dropping = 1;
    g->after_fall = 0;
    g->phase = PHASE_FALL;
}

static void thwomp_tick(Game *g, unsigned held, unsigned pressed)
{
    int speed = g->thwomp_again ? HELD : g->dropping ? DROP : held & IN_DOWN ? HELD : own_speed(g);
    if (!g->thwomp_again)
        steer(g, held, 1);
    if (move_down(g, speed, 1) && !g->dir) {
        if (g->dropping || held & IN_DOWN || g->grounded++ >= 6) {
            g->events |= EV_THWOMP;
            rest_on_columns(g);
            if (choose_crush(g))
                g->phase = PHASE_CRUSH;
            else
                after_crush(g);
            return;
        }
    }
    if (pressed & IN_DROP)
        g->dropping = 1;
}

static void crush_tick(Game *g)
{
    int c = g->x / CELL + 1;
    if (++g->squash < 3) {
        g->y -= 2;
        return;
    }
    if (g->crush_a)
        squash_lowest(g, c);
    if (g->crush_b)
        squash_lowest(g, c + 1);
    g->squash = g->crush_a = g->crush_b = 0;
    rest_on_columns(g);
    if (!choose_crush(g))
        after_crush(g);
}

/* ---- interface ------------------------------------------------------------- */

void game_start(Game *g, int mode, uint32_t seed)
{
    uint8_t *p = (uint8_t *)g;
    for (unsigned i = 0; i < sizeof *g; i++)
        p[i] = 0;
    g->mode = mode;
    g->seed = seed;
    for (int c = 0; c < COLS + 2; c++)
        for (int r = 0; r < ROWS; r++) {
            g->color[c][r] = -1;
            g->state[c][r] = c == 0 || c == COLS + 1 || r == 0 ? WALL : EMPTY;
        }
    g->level = 1;
    g->time = TIME_LIMIT;
    g->next = new_piece(g);
    deal(g);
}

void game_tick(Game *g, unsigned held, unsigned pressed)
{
    g->events = 0;
    g->n_gone = 0;
    if (g->phase == PHASE_OVER)
        return;
    g->ticks++;
    g->old_x = g->x;
    g->old_y = g->y;
    if (g->mode == MODE_TIMED && !--g->time) {
        g->phase = PHASE_OVER;
        g->events |= EV_TIME_UP;
        return;
    }
    switch (g->phase) {
    case PHASE_DEAL:
        if (!--g->count)
            g->phase = g->piece.a == THWOMP ? PHASE_THWOMP : PHASE_PIECE;
        break;
    case PHASE_PIECE:
        piece_tick(g, held, pressed);
        break;
    case PHASE_THWOMP:
        thwomp_tick(g, held, pressed);
        break;
    case PHASE_CRUSH:
        crush_tick(g);
        break;
    case PHASE_FALL:
        if (fall(g))
            break;
        if (g->after_fall)
            deal(g);
        else
            resolve(g);
        break;
    }
}
