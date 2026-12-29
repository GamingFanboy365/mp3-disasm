/* The rules of Mario's Puzzle Party Pro, free of any hardware access.
 *
 * Written from what the N64 code does (overlay 31, see README.md).
 * One tick is 1/30 second, like a frame of the N64 game.
 */
#ifndef RULES_H
#define RULES_H

#include <stdint.h>

enum {
    COLS = 4,             /* columns 1..4; 0 and 5 are walls */
    ROWS = 40,            /* half rows; row 0 is the floor, 1..20 are visible */
    TOP_ROW = 20,
    HALF = 7,             /* pixels of a half row */
    CELL = 14,            /* pixels of a block */
    BOARD_W = COLS * CELL,
    BOARD_H = TOP_ROW * HALF,
    COLORS = 6,
    GARBAGE = 6,
    THWOMP = 7,
    MAX_FALLERS = 96,
    TIME_LIMIT = 5400     /* three minutes */
};

enum { EMPTY, LOWER, UPPER, SQUASHED, WALL };     /* what a half row holds */

/* MODE_SPEED is not in the N64 game: endless, but the pieces fall faster and faster. */
enum { MODE_ENDLESS, MODE_TIMED, MODE_SPEED, MODES };

enum {
    PHASE_DEAL,           /* the next piece moves to the board */
    PHASE_PIECE,          /* the player steers a pair */
    PHASE_THWOMP,         /* the player steers a Thwomp */
    PHASE_CRUSH,
    PHASE_FALL,           /* loose blocks drop */
    PHASE_OVER
};

enum {                    /* things that happened in a tick */
    EV_CLEAR = 1 << 0, EV_LAND = 1 << 1, EV_THWOMP = 1 << 2, EV_CRUSH = 1 << 3,
    EV_GARBAGE = 1 << 4, EV_DEAL = 1 << 5, EV_ROTATE = 1 << 6, EV_OVER = 1 << 7,
    EV_TIME_UP = 1 << 8, EV_MOVE = 1 << 9
};

enum { IN_LEFT = 1, IN_RIGHT = 2, IN_DOWN = 4, IN_ROTATE = 8, IN_DROP = 16 };

/* Heights are in pixels from the floor to the lower edge of a block. */
typedef struct {
    int8_t color, col;
    uint8_t squashed, landed;
    int16_t y, old_y, target;
    uint8_t speed;        /* half pixels per tick */
    uint8_t loud;
} Faller;

typedef struct {
    int8_t a, b;          /* lower and upper block; a == THWOMP for a Thwomp */
} Piece;

typedef struct { uint8_t col, row, color; } Gone;

typedef struct {
    uint8_t state[COLS + 2][ROWS];
    int8_t color[COLS + 2][ROWS];
    Faller fallers[MAX_FALLERS];
    int n_fallers;
    Piece piece, next;
    int x, old_x, goal_x, dir;           /* left edge of the piece in pixels */
    int y, old_y;
    int dropping, grounded;
    int squash;            /* 0..2 while a block gets flat */
    int crush_a, crush_b;
    int thwomp_again;
    int phase, count, after_fall;
    int chain, chain_gain;               /* points of the last clear */
    int cleared;                         /* since the last Thwomp */
    int level;                           /* hundreds of points reached, plus 1 */
    int score, mode, time, ticks, lost;
    uint32_t seed;
    uint32_t events;
    Gone gone[80];                       /* cells removed in this tick */
    int n_gone;
} Game;

void game_start(Game *g, int mode, uint32_t seed);
void game_tick(Game *g, unsigned held, unsigned pressed);
int column_height(const Game *g, int col);        /* first empty half row */

#endif
