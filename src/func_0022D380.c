// func_0022D380: byte-matched (objdiff 100%), readable C (lane MATCH-9, 2026-11-17; was a NEARMISS at 98.12).
// The residual (114 rows, never classified) was saved-register colouring only. The state-2
// row loop has its own locals (row2, i2, dy2, y2, ty2, xl2, xr2) instead of reusing the
// state-1 loop's: as one variable each, the two loops shared a saved register that the
// original gives to different values. With the locals split, the declaration order decides
// the saved registers: i, y, st, x, row, dy, x2, ty, v, t, then i2, pB, y2, row2, dy2, ty2.
// Found by a greedy search over single-declaration moves, then the 720 orders of the last six.
//
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 0

typedef struct {
    unsigned int rgb;
    unsigned char r;
    unsigned char g;
    unsigned char b;
    unsigned char ofs;
} TextCol;

typedef struct {
    int type;
    char *str;
} CreditRow;

typedef struct {
    unsigned char state;   /* 0x00 */
    char pad1[7];
    float y;               /* 0x08 */
    char pad2[8];
    int cnt;               /* 0x14 */
    int timer;             /* 0x18 */
    float frac;            /* 0x1C */
} CreditState;

extern int float_to_int(float);
extern float func_0011DF78(float);
extern int func_001CC170(char *);
extern void func_001CC1E0(int, int, int, int, int, char *, void *);
extern void func_00207F80(int, int, int, int, int, unsigned int);

extern CreditState D_00822CD0;
extern CreditRow D_00268B40[];

int func_0022D380(void) {
    TextCol colA;
    TextCol colB;
    int i;
    int y;
    CreditState *st;
    int x;
    CreditRow *row;
    int dy;
    int x2;
    int ty;
    int v;
    float t;
    int i2;
    unsigned char *pB;
    int y2;
    CreditRow *row2;
    int dy2;
    int ty2;
    int xl2;
    int xr2;

    st = &D_00822CD0;
    pB = (unsigned char *)&colB;
    colA.rgb = 0x606060;
    colA.r = 0x80;
    colA.g = 0;
    colA.ofs = 0;
    *(unsigned int *)pB = 0x606060;
    colB.r = 0x28;
    colB.g = 0;
    colB.ofs = 0;

    switch (st->state) {
    case 0:
        st->state += 1;
        st->cnt = 0;
        st->y = -(0.5f * (float)st->cnt);
        st->frac = -(0.5f * (float)st->cnt);
        while (st->frac < 0.0f) {
            st->frac += 1.0f;
        }
        break;
    case 1:
        st->y -= 0.5f;
        st->frac -= 0.5f;
        t = st->y;
        st->frac = func_0011DF78(t - (float)float_to_int(t));
        if (st->y < 0.0f) {
            if (st->frac == 0.5f) v = 0; else v = 12;
            colA.ofs = v;
            if (st->frac == 0.5f) v = 0; else v = 12;
            colB.ofs = v;
        } else {
            if (st->frac == 0.5f) v = 12; else v = 0;
            colA.ofs = v;
            if (st->frac == 0.5f) v = 12; else v = 0;
            colB.ofs = v;
        }
        for (row = D_00268B40, i = 0, dy = 0; ; row++, dy += 0x15, i++) {
            y = float_to_int(st->y);
            y += dy;
            ty = row->type;
            if (ty == 4) {
                if (y < 0x70) {
                    st->state += 1;
                    st->timer = 200;
                }
                break;
            }
            if (y <= -0x90) {
                continue;
            }
            if (y >= 0x91) {
                break;
            }
            {
                switch (ty) {
                case 3:
                    func_001CC1E0(1, -(func_001CC170(row->str) >> 1) + 0x7FF, y + 0x800, 10, 20, row->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row->str) >> 1) + 0x801, y + 0x800, 10, 20, row->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row->str) >> 1) + 0x800, y + 0x800, 10, 20, row->str, &colA);
                    break;
                case 2:
                    func_001CC1E0(1, -(func_001CC170(row->str) >> 1) + 0x7FF, y + 0x800, 10, 20, row->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row->str) >> 1) + 0x801, y + 0x800, 10, 20, row->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row->str) >> 1) + 0x800, y + 0x800, 10, 20, row->str, &colA);
                    break;
                case 1:
                    func_001CC1E0(1, -(func_001CC170(row->str) >> 1) + 0x7FF, y + 0x800, 10, 20, row->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row->str) >> 1) + 0x801, y + 0x800, 10, 20, row->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row->str) >> 1) + 0x800, y + 0x800, 10, 20, row->str, &colA);
                    x = -(func_001CC170(row->str) >> 1);
                    x2 = x + func_001CC170(row->str);
                    func_00207F80(1, (x + 0x800) << 4, ((y + 0x80C) << 4) + colA.ofs,
                                  (x2 + 0x802) << 4,
                                  ((y + 0x80D) << 4) + colA.ofs, 0x80808080);
                    break;
                }
            }
        }
        st->cnt += 1;
        break;
    case 2:
        t = st->y;
        st->frac = func_0011DF78(t - (float)float_to_int(t));
        if (st->y < 0.0f) {
            if (st->frac == 0.5f) v = 0; else v = 12;
            colA.ofs = v;
            if (st->frac == 0.5f) v = 0; else v = 12;
            colB.ofs = v;
        } else {
            if (st->frac == 0.5f) v = 12; else v = 0;
            colA.ofs = v;
            if (st->frac == 0.5f) v = 12; else v = 0;
            colB.ofs = v;
        }
        for (row2 = D_00268B40, i2 = 0, dy2 = 0; ; row2++, dy2 += 0x15, i2++) {
            ty2 = row2->type;
            if (ty2 == 4) {
                break;
            }
            y2 = float_to_int(st->y);
            y2 += dy2;
            if (y2 <= -0x90) {
                continue;
            }
            if (y2 >= 0x91) {
                break;
            }
            {
                switch (ty2) {
                case 3:
                    func_001CC1E0(1, -(func_001CC170(row2->str) >> 1) + 0x7FF, y2 + 0x800, 10, 20, row2->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row2->str) >> 1) + 0x801, y2 + 0x800, 10, 20, row2->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row2->str) >> 1) + 0x800, y2 + 0x800, 10, 20, row2->str, &colA);
                    break;
                case 2:
                    func_001CC1E0(1, -(func_001CC170(row2->str) >> 1) + 0x7FF, y2 + 0x800, 10, 20, row2->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row2->str) >> 1) + 0x801, y2 + 0x800, 10, 20, row2->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row2->str) >> 1) + 0x800, y2 + 0x800, 10, 20, row2->str, &colA);
                    break;
                case 1:
                    func_001CC1E0(1, -(func_001CC170(row2->str) >> 1) + 0x7FF, y2 + 0x800, 10, 20, row2->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row2->str) >> 1) + 0x801, y2 + 0x800, 10, 20, row2->str, pB);
                    func_001CC1E0(1, -(func_001CC170(row2->str) >> 1) + 0x800, y2 + 0x800, 10, 20, row2->str, &colA);
                    xl2 = -(func_001CC170(row2->str) >> 1);
                    xr2 = xl2 + func_001CC170(row2->str);
                    func_00207F80(1, (xl2 + 0x800) << 4, ((y2 + 0x80C) << 4) + colA.ofs,
                                  (xr2 + 0x802) << 4,
                                  ((y2 + 0x80D) << 4) + colA.ofs, 0x80808080);
                    break;
                }
            }
        }
        st->timer -= 1;
        if (st->timer < 0) {
            return 1;
        }
        break;
    }
    return 0;
}
