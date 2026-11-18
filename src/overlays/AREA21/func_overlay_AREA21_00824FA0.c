// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 0
// AREA21 overlay, runtime 0x00824FE0 (splat/link name 00824FA0; overlay code
//  is linked 0x40 below where it runs), 0xB18 bytes.
// Byte-identical (tools/overlay/overlay_match.py check AREA21; lane
//  MATCH-OVL2).
// Role: effect object (no static reference), child of the object at +0x24
//  (par). Work area W at +0x1F0: n saved positions v[], n phases ph[], a
//  strength f0, a table of par child slots (tbl) with its length n, a seed.
//  State 0: +0xD selects the table: 6 -> 0x82B090 with 7 entries, mode
//  (+5) 0; 7 -> 0x82B0B0 with 12 entries, mode 3. Clears v[] to (0, 0, 0, 1)
//  and ph[], seed = func_00122BB8(), f0 = 1, state 1, +6 = 0.
//  State 1: ends (state 3) when par's state is 3. Otherwise by mode (+5),
//  where obj(k) is par's child pointer at +0x110 + 4 * tbl[k] and its
//  position is at +0xC0:
//   0, 4: f0 = 0.
//   1: every entry whose saved y was below -40 and whose object y is now
//    above: func_001EFD20(0x80000047) at (x, 20, z - 10 * k / 7); f0 = 1.
//   2: f0 restarts at 1 when the mode just changed, then falls by 1/60 to
//    0; every entry whose saved y was above 50 and is now below:
//    func_001EFD20 at (x, 20, z - 30 * k / 7), id 0x80000059 for entry 0 and
//    0x80000047 for the others.
//   3: f0 = 0; every entry with -10 < y < 20 gets 0x80000047 at (x, 20, z)
//    on frames where D_70003B68 is a multiple of 12.
//   10: for entries 6 and 9, when the saved y was above 46 and is now below:
//    three func_001EFD20(2) at the object matrix (+0x90, func_001026A0)
//    applied to (15 * i, 0, 0, 1), y forced to 40. Every 12th frame one more
//    at child slot 7 or 19 (random bit) from (10, 0, 0, 1), y 40, and the
//    returned object's +0x38 word is cleared.
//   11, 12: three func_001EFD20(2) at entry 6 / 9 the same way (y kept),
//    then mode 0.
//   0x63: state 3, f0 = 0.
//  Then func_0021B9A0(2, 0, 0) / (3, 0, 2000); when f0 != 0, one packet per
//  entry: matrix at D_700036A0 (identity, func_00102BB0 by pi, translated
//  to the object position, y + 20), a seeded random (seed * 37 + 11, bits
//  16..31 / 65535 + 0.0001) at D_70003A20, and when the matrix y is above
//  10: func_001CFB50(pkt, 0, D_700036A0, ph, random, f0, 0.1, 20) queued by
//  func_001CFBE0(func_001CCF70(D_700036D0), 5, 0x82B000, pkt, 0). ph += 0.015,
//  wrapping above 2.0. func_0021B9A0(1, 0, 0), +6 = mode, and v[] takes the
//  object positions (func_00102948). States 2 / 3: func_001AFC10.
// Matching notes: one counter variable (j) serves the clear loop, the mode
//  1 / 2 loops, the mode 10 outer loop and the two closing loops, so its
//  first use is the clear loop (docs/fanout/MATCHING_GUIDE.md "first web");
//  mode 2 compares +6 with +5 itself; the random child slot index is
//  scaled before par is added; the last fog call stages one zero through an
//  int local (idiom-24 family).
typedef struct {
    float v[12][4];
    float ph[12];
    float f0;
    int *tbl;
    int n;
    int seed;
} W;
extern float D_700038A0[4];
extern float D_700036A0[];
extern float D_700036D0[];
extern int D_70003B68[];
extern float D_70003A20;
extern int D_overlay_AREA21_0082B090[];
extern int D_overlay_AREA21_0082B0B0[];
extern char D_overlay_AREA21_0082B000[];
extern void func_001026A0(void *dst, void *m, void *v);
extern void func_00102918(void *a, void *b, void *c);
extern void func_00102948(void *a, void *b);
extern void func_001029C0(void *m);
extern void func_00102BB0(void *a, void *b, float f);
extern int func_00122BB8(void);
extern void func_001AFC10(unsigned char *self);
extern int func_001CCF70(void *p);
extern void func_001CFB50(void *p, int a1, void *a2, float f12, float f13, float f14, float f15, float f16);
extern void func_001CFBE0(int h, int a1, void *a2, void *a3, int t0);
extern unsigned char *func_001EFD20(int id, void *pos);
extern void func_0021B9A0(int a, float f12, float f13);

#define OBJ(k) (*(unsigned char **)(par + (k) * 4 + 0x110))

void func_overlay_AREA21_00824FA0(unsigned char *self) {
    int pkt[24];
    int i;
    int seed;
    unsigned char *par = *(unsigned char **)(self + 0x24);
    W *w = (W *)(self + 0x1F0);
    int k;
    int j;
    int h;
    unsigned char *r;
    switch (self[4]) {
    case 0:
        switch (self[0xD]) {
        case 6:
            self[5] = 0;
            w->tbl = D_overlay_AREA21_0082B090;
            w->n = 7;
            break;
        case 7:
            self[5] = 3;
            w->tbl = D_overlay_AREA21_0082B0B0;
            w->n = 12;
            break;
        }
        for (j = 0; j < w->n; j++) {
            w->v[j][0] = 0.0f;
            w->v[j][1] = 0.0f;
            w->v[j][2] = 0.0f;
            w->v[j][3] = 1.0f;
            w->ph[j] = 0.0f;
        }
        w->seed = func_00122BB8();
        w->f0 = 1.0f;
        self[4] = 1;
        self[6] = 0;
    case 1:
        if (par[4] == 3) {
            self[4] = 3;
            break;
        }
        switch (self[5]) {
        case 0:
            w->f0 = 0.0f;
            break;
        case 1:
            for (j = 0; j < w->n; j++) {
                if (w->v[j][1] < -40.0f && !(*(float *)(OBJ(w->tbl[j]) + 0xC4) <= -40.0f)) {
                    D_700038A0[1] = 20.0f;
                    D_700038A0[0] = *(float *)(OBJ(w->tbl[j]) + 0xC0);
                    D_700038A0[2] = *(float *)(OBJ(w->tbl[j]) + 0xC8) - 10.0f * ((float)j / 7.0f);
                    func_001EFD20(0x80000047, D_700038A0);
                }
            }
            w->f0 = 1.0f;
            break;
        case 2:
            if (self[6] != self[5]) {
                w->f0 = 1.0f;
            }
            w->f0 -= 0.016666668f;
            if (w->f0 < 0.0f) {
                w->f0 = 0.0f;
            }
            for (j = 0; j < w->n; j++) {
                if (!(w->v[j][1] <= 50.0f) && *(float *)(OBJ(w->tbl[j]) + 0xC4) < 50.0f) {
                    D_700038A0[1] = 20.0f;
                    D_700038A0[0] = *(float *)(OBJ(w->tbl[j]) + 0xC0);
                    D_700038A0[2] = *(float *)(OBJ(w->tbl[j]) + 0xC8) - 30.0f * ((float)j / 7.0f);
                    if (j == 0) {
                        func_001EFD20(0x80000059, D_700038A0);
                    } else {
                        func_001EFD20(0x80000047, D_700038A0);
                    }
                }
            }
            break;
        case 3:
            w->f0 = 0.0f;
            for (k = 0; k < w->n; k++) {
                float y = *(float *)(OBJ(w->tbl[k]) + 0xC4);
                if (!(y <= -10.0f) && y < 20.0f) {
                    D_700038A0[1] = 20.0f;
                    D_700038A0[0] = *(float *)(OBJ(w->tbl[k]) + 0xC0);
                    D_700038A0[2] = *(float *)(OBJ(w->tbl[k]) + 0xC8);
                    if (D_70003B68[0] % 12 == 0) {
                        func_001EFD20(0x80000047, D_700038A0);
                    }
                }
            }
            break;
        case 4:
            w->f0 = 0.0f;
            break;
        case 10:
            for (j = 0; j < 2; j++) {
                switch (j) {
                case 0:
                    k = 6;
                    break;
                case 1:
                    k = 9;
                    break;
                }
                if (!(w->v[k][1] <= 46.0f) && *(float *)(OBJ(w->tbl[k]) + 0xC4) < 46.0f) {
                    for (i = 0; i < 3; i++) {
                        D_700038A0[0] = 15.0f * (float)i;
                        D_700038A0[1] = 0.0f;
                        D_700038A0[2] = 0.0f;
                        D_700038A0[3] = 1.0f;
                        func_001026A0(D_700038A0, OBJ(w->tbl[k]) + 0x90, D_700038A0);
                        D_700038A0[1] = 40.0f;
                        func_001EFD20(2, D_700038A0);
                    }
                }
            }
            if (D_70003B68[0] % 12 == 0) {
                h = (func_00122BB8() & 1) ? 7 : 0x13;
                D_700038A0[0] = 10.0f;
                D_700038A0[1] = 0.0f;
                D_700038A0[2] = 0.0f;
                D_700038A0[3] = 1.0f;
                func_001026A0(D_700038A0, *(unsigned char **)((unsigned char *)(h * 4) + (int)par + 0x110) + 0x90, D_700038A0);
                D_700038A0[1] = 40.0f;
                r = func_001EFD20(2, D_700038A0);
                if (r != 0) {
                    *(int *)(r + 0x38) = 0;
                }
            }
            break;
        case 11:
            for (i = 0; i < 3; i++) {
                D_700038A0[0] = 15.0f * (float)i;
                D_700038A0[1] = 0.0f;
                D_700038A0[2] = 0.0f;
                D_700038A0[3] = 1.0f;
                func_001026A0(D_700038A0, OBJ(w->tbl[6]) + 0x90, D_700038A0);
                func_001EFD20(2, D_700038A0);
            }
            self[5] = 0;
            break;
        case 12:
            for (i = 0; i < 3; i++) {
                D_700038A0[0] = 15.0f * (float)i;
                D_700038A0[1] = 0.0f;
                D_700038A0[2] = 0.0f;
                D_700038A0[3] = 1.0f;
                func_001026A0(D_700038A0, OBJ(w->tbl[9]) + 0x90, D_700038A0);
                func_001EFD20(2, D_700038A0);
            }
            self[5] = 0;
            break;
        case 0x63:
            self[4] = 3;
            w->f0 = 0.0f;
            break;
        }
        func_0021B9A0(2, 0.0f, 0.0f);
        func_0021B9A0(3, 0.0f, 2000.0f);
        if (w->f0 != 0.0f) {
            seed = w->seed;
            for (j = 0; j < w->n; j++) {
                float rr;
                func_001029C0(D_700036A0);
                func_00102BB0(D_700036A0, D_700036A0, 3.1415927f);
                func_00102918(D_700036A0, D_700036A0, OBJ(w->tbl[j]) + 0xC0);
                D_700036D0[2] += 20.0f;
                rr = (float)((seed >> 16) & 0xFFFF);
                rr = rr / 65535.0f;
                rr += 0.0001f;
                seed = seed * 37 + 11;
                D_70003A20 = rr;
                if (!(D_700036D0[1] <= 10.0f)) {
                    int hh = func_001CCF70(D_700036D0);
                    func_001CFB50(pkt, 0, D_700036A0, w->ph[j], D_70003A20, w->f0, 0.1f, 20.0f);
                    func_001CFBE0(hh, 5, D_overlay_AREA21_0082B000, pkt, 0);
                }
                w->ph[j] += 0.015f;
                if (!(w->ph[j] <= 2.0f)) {
                    w->ph[j] -= 1.0f;
                }
            }
        }
        { int n = 1; float z = 0.0f / (float)n; func_0021B9A0(1, 0.0f, z); }
        self[6] = self[5];
        for (j = 0; j < w->n; j++) {
            func_00102948(w->v[j], OBJ(w->tbl[j]) + 0xC0);
        }
        break;
    case 2:
    case 3:
        func_001AFC10(self);
        break;
    }
}
