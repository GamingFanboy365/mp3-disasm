/* Tests of rules.c on the PC: single situations, then many random games. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../rules.h"

static Game g;

static void empty(int mode)
{
    game_start(&g, mode, 1);
    for (int c = 1; c <= COLS; c++)
        for (int r = 1; r < ROWS; r++) {
            g.state[c][r] = EMPTY;
            g.color[c][r] = -1;
        }
}

/* Fills a column from the floor up; a lower case letter is a squashed block. */
static void column(int c, const char *s)
{
    static const char names[] = "WKRBYGX";
    int r = 1;
    for (; *s; s++) {
        int flat = *s >= 'a', color = strchr(names, flat ? *s - 32 : *s) - names;
        g.state[c][r] = flat ? SQUASHED : LOWER;
        g.color[c][r++] = color;
        if (!flat) {
            g.state[c][r] = UPPER;
            g.color[c][r++] = color;
        }
    }
}

static const char *read_column(int c)
{
    static char b[4][48];
    static int k;
    char *start = b[k = (k + 1) & 3], *p = start;
    for (int r = 1; r < ROWS && g.state[c][r] != EMPTY; r++)
        if (g.state[c][r] == LOWER || g.state[c][r] == SQUASHED)
            *p++ = "WKRBYGX"[g.color[c][r]] + (g.state[c][r] == SQUASHED ? 32 : 0);
    *p = 0;
    return start;
}

/* Gives the player this pair (lower, upper) and drops it into a column. */
static int drop(int a, int b, int col)
{
    int ticks = 0;
    g.piece = (Piece){ a, b };
    g.phase = a == THWOMP ? PHASE_THWOMP : PHASE_PIECE;
    g.x = g.old_x = g.goal_x = (col - 1) * CELL;
    g.y = g.old_y = 16 * HALF;
    g.dir = g.dropping = g.grounded = g.thwomp_again = 0;
    do
        game_tick(&g, 0, ticks ? 0 : IN_DROP);
    while (++ticks < 2000 && g.phase != PHASE_DEAL && g.phase != PHASE_OVER);
    assert(ticks < 2000);
    return ticks;
}

#define COLUMN(c, want) do { \
    if (strcmp(read_column(c), want)) { \
        printf("line %d: column %d is \"%s\", not \"%s\"\n", __LINE__, c, read_column(c), want); \
        exit(1); } } while (0)
#define SAME(a, b) do { int a_ = (a), b_ = (b); if (a_ != b_) { \
        printf("line %d: %s is %d, not %d\n", __LINE__, #a, a_, b_); exit(1); } } while (0)

enum { W, K, R, B, Y, G };

static void check_board(void)
{
    for (int c = 1; c <= COLS; c++) {
        int top = column_height(&g, c);
        assert(top <= 23);
        for (int r = 1; r < ROWS; r++) {
            int s = g.state[c][r];
            assert(s <= SQUASHED);
            assert((s == EMPTY) == (g.color[c][r] == -1));
            if (r >= top && g.phase == PHASE_DEAL)
                assert(s == EMPTY);
            if (s == LOWER)
                assert(g.state[c][r + 1] == UPPER && g.color[c][r + 1] == g.color[c][r]);
            if (s == UPPER)
                assert(g.state[c][r - 1] == LOWER);
        }
    }
    for (int c = 0; c <= COLS + 1; c += COLS + 1)
        for (int r = 0; r < ROWS; r++)
            assert(g.state[c][r] == WALL);
}

/* No group may be left when a new piece is dealt. */
static void check_rest(void)
{
    for (int c = 1; c <= COLS; c++)
        for (int r = 1; r < 24; r++) {
            int k = g.color[c][r];
            if (k < 0 || k == GARBAGE)
                continue;
            assert(g.color[c + 1][r] != k);
            if (g.state[c][r] != LOWER)
                assert(g.color[c][r + 1] != k);
        }
}

static void situations(void)
{
    empty(MODE_ENDLESS);                 /* nothing matches */
    drop(R, B, 1);
    COLUMN(1, "RB");
    SAME(g.score, 0);

    empty(MODE_ENDLESS);                 /* two of a colour go, the rest falls */
    column(1, "R");
    drop(R, B, 1);
    COLUMN(1, "B");
    SAME(g.score, 2);

    empty(MODE_ENDLESS);                 /* sideways, and a chain: 2*1 + 2*2 */
    column(1, "WB");
    column(2, "R");
    drop(R, B, 3);
    COLUMN(1, "WB");
    COLUMN(3, "B");
    SAME(g.score, 2);
    empty(MODE_ENDLESS);
    column(1, "B");
    column(2, "R");
    drop(R, B, 2);
    COLUMN(1, "");
    COLUMN(2, "");
    SAME(g.score, 2 + 4);
    SAME(g.cleared, 4);

    empty(MODE_ENDLESS);                 /* garbage goes with its neighbour, for no points */
    column(1, "XX");
    column(2, "R");
    drop(R, B, 2);
    COLUMN(1, "");
    COLUMN(2, "B");
    SAME(g.score, 2);
    SAME(g.cleared, 2);

    empty(MODE_ENDLESS);                 /* garbage alone does not match */
    column(1, "XX");
    column(2, "XX");
    drop(R, B, 3);
    COLUMN(1, "XX");
    SAME(g.score, 0);

    empty(MODE_ENDLESS);                 /* a Thwomp stops when the fuller column is flat */
    column(2, "RBY");
    column(3, "GW");
    drop(THWOMP, THWOMP, 2);
    COLUMN(2, "rby");
    COLUMN(3, "gW");
    SAME(g.score, 0);
    empty(MODE_ENDLESS);                 /* flat neighbours match */
    column(2, "RB");
    column(3, "BR");
    column(4, "");
    drop(THWOMP, THWOMP, 2);
    COLUMN(2, "rb");
    COLUMN(3, "br");
    empty(MODE_ENDLESS);
    column(2, "RB");
    column(3, "RY");
    g.score = 0;
    drop(THWOMP, THWOMP, 2);
    COLUMN(2, "b");
    COLUMN(3, "y");
    SAME(g.score, 2);

    empty(MODE_ENDLESS);                 /* ten blocks bring a Thwomp, once */
    g.cleared = 10;
    drop(R, B, 1);
    SAME(g.next.a, THWOMP);
    drop(R, B, 1);
    SAME(g.piece.a, THWOMP);
    assert(g.next.a != THWOMP);
    SAME(g.cleared, 0);

    empty(MODE_ENDLESS);                 /* 4 garbage blocks at 100, 5 at 200, at most 8 */
    for (int n = 4, level = 1; level < 9; level++, n += n < 8) {
        int blocks = 0;
        empty(MODE_ENDLESS);
        g.level = level;
        g.score = 100 * level;
        drop(R, B, 1);
        for (int c = 1; c <= COLS; c++)
            for (const char *p = read_column(c); *p; p++)
                blocks += *p == 'X';
        SAME(blocks, n);
        SAME(g.level, level + 1);
    }

    empty(MODE_ENDLESS);                 /* the columns that a piece can start in */
    column(2, "RBRBRBRBR");
    drop(W, K, 1);
    SAME(g.x, 2 * CELL);
    column(3, "BRBRBRBRB");
    drop(Y, G, 1);
    SAME(g.x, 0);

    for (int mode = 0; mode < MODES; mode++)     /* only the speed mode gets faster */
        for (int level = 1; level <= 12; level++) {
            int up = mode != MODE_SPEED ? 0 : level > 9 ? 8 : level - 1;
            empty(mode);
            g.phase = PHASE_PIECE;
            g.y = 16 * HALF;
            g.level = level;
            for (int i = 0; i < 10; i++)
                game_tick(&g, 0, 0);
            assert(16 * HALF - g.y == 20 + 5 * up);
        }
    empty(MODE_SPEED);                   /* at top speed there is time for two columns */
    g.level = 20;
    for (int c = 1; c <= COLS; c++)
        column(c, c & 1 ? "WKRBY" : "KRBYW");
    g.piece = (Piece){ 4, 5 };
    g.phase = PHASE_PIECE;
    g.x = g.old_x = g.goal_x = CELL;
    g.y = g.old_y = 16 * HALF;
    while (g.phase == PHASE_PIECE)
        game_tick(&g, IN_RIGHT, 0);
    SAME(column_height(&g, 4), 15);

    game_start(&g, MODE_TIMED, 5);       /* three minutes */
    g.time = 3;
    game_tick(&g, 0, 0);
    game_tick(&g, 0, 0);
    assert(g.phase != PHASE_OVER);
    game_tick(&g, 0, 0);
    SAME(g.phase, PHASE_OVER);
    SAME(g.lost, 0);
    game_start(&g, MODE_TIMED, 5);
    SAME(g.time, 3 * 60 * 30);
}

int main(int argc, char **argv)
{
    int games = argc > 1 ? atoi(argv[1]) : 750, first = argc > 2 ? atoi(argv[2]) : 0;
    int best = 0, thwomps = 0, longest = 0;
    long ticks = 0, total = 0;

    situations();
    srand(first + 1);
    for (int n = first; n < first + games; n++) {
        int phase = -1, t = 0;
        game_start(&g, n % MODES, n * 7919u);
        while (g.phase != PHASE_OVER && t < 200000) {
            unsigned held = rand() & 7 & rand(), taps = rand() % 6 ? 0 : IN_ROTATE;
            if (rand() % 12 == 0)
                taps |= IN_DROP;
            int score = g.score;
            game_tick(&g, held, taps);
            assert(g.score >= score);
            check_board();
            if (g.phase == PHASE_DEAL && phase != PHASE_DEAL && !(g.events & EV_GARBAGE)
                    && !g.after_fall)
                check_rest();
            if (g.phase == PHASE_THWOMP && phase != PHASE_THWOMP)
                thwomps++;
            phase = g.phase;
            t++;
        }
        assert(g.phase == PHASE_OVER);
        ticks += t;
        total += g.score;
        longest = t > longest ? t : longest;
        best = g.score > best ? g.score : best;
    }
    assert(thwomps > games / 4);
    printf("rules: all situations right; %d random games, %ld ticks, best score %d, "
           "average %.1f, %d Thwomp turns, longest game %d ticks\n",
           games, ticks, best, (double)total / games, thwomps, longest);
    return 0;
}
