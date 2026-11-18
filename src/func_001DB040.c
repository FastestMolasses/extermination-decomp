// func_001DB040: byte-matched (objdiff 100%), readable C (lane MATCH-4, 2026-11-17; was a 99.41% NEARMISS,
// before that an asm-word body). Damping, spring and 4 + stiffness are hoisted into locals; velocity uses
// compound *= / +=; loop counters declared j, i. The final integration loop has its own counters,
// declared `int x, y;` (inner first) and used as y outer, x inner: a counter's first range is
// coloured before the compiler's cell pointer and takes the lower register, as in the original
// (reusing i / j, or declaring y before x, swaps the two).
//
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 0
//
// Steps the 32x32 water / heat-haze height grid (struct grid, also used by
// func_001DB480). Per cell, with clamped neighbours (edges reuse the edge row or
// column): lap = up + (down + (left + right)) - (4 + stiff) * h; vel = vel * damp;
// vel += lap * k; u = 2 * (left - right); v = 2 * (down - up), where 'down' is row
// i - 1. Then one random cell (row and column = (rand() >> 16) % 32 each, two
// func_00122BB8 calls) gets vel += impulse (+0x400C). Finally every height
// integrates h += vel, clamped to at most 70.0.
struct cell {
    float u;        /* 0x0 slope along the row (written here) */
    float v;        /* 0x4 slope along the column */
    float vel;      /* 0x8 height velocity */
    float h;        /* 0xC height */
};

struct grid {
    struct cell c[32][32];
    float damp;     /* 0x4000 */
    float k;        /* 0x4004 */
    float stiff;    /* 0x4008 */
    float impulse;  /* 0x400C */
};

extern int func_00122BB8(void);

void func_001DB040(struct grid *g) {
    int j, i;
    int x, y;
    int im, ip, jm, jp;
    int r, c;
    float lap, h;
    float damp, k, stiff;

    stiff = 4.0f + g->stiff;
    damp = g->damp;
    k = g->k;
    for (i = 0; i < 32; i++) {
        im = i - 1;
        ip = i + 1;
        if (im < 0) {
            im = 0;
        }
        if (ip >= 32) {
            ip = 31;
        }
        for (j = 0; j < 32; j++) {
            jm = j - 1;
            jp = j + 1;
            if (jm < 0) {
                jm = 0;
            }
            if (jp >= 32) {
                jp = 31;
            }
            lap = g->c[ip][j].h + (g->c[im][j].h + (g->c[i][jm].h + g->c[i][jp].h))
                - stiff * g->c[i][j].h;
            g->c[i][j].vel *= damp;
            g->c[i][j].vel += lap * k;
            g->c[i][j].u = 2.0f * (g->c[i][jm].h - g->c[i][jp].h);
            g->c[i][j].v = 2.0f * (g->c[im][j].h - g->c[ip][j].h);
        }
    }

    r = (func_00122BB8() >> 16) % 32;
    c = (func_00122BB8() >> 16) % 32;
    g->c[r][c].vel += g->impulse;

    for (y = 0; y < 32; y++) {
        for (x = 0; x < 32; x++) {
            h = g->c[y][x].h;
            h += g->c[y][x].vel;
            if (h > 70.0f) {
                h = 70.0f;
            }
            g->c[y][x].h = h;
        }
    }
}
