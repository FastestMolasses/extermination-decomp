// NEARMISS func_overlay_AREA21_00824370 (99.48%, mwcc 2.3.3; linked from its splat .s)
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 0
// AREA21 overlay, runtime 0x008243B0 (splat/link name 00824370; overlay code
//  is linked 0x40 below where it runs), 0x93C bytes.
// Role: sub 0 placement [52]: a 14-step packet effect. State 0: four random
//  phases at +0x1F0..+0x1FC (func_00122BB8() / 2^31) and a seed at +0x200.
//  State 1: detail flags 7 and three scales a = b = c = 1.0; when
//  D_008101E4 == 3 the short D_0081024E selects: 29 / 31 clear all three flag
//  bits, 30 clears bit 0 and sets b = c = 0.5, 32 sets b = c = 0.75; any
//  other D_008101E4 sets a = b = c = 0.5. Between func_0021B9A0(2, 0, 100000) /
//  func_0021B9A0(3, 0, 1000000) and func_0021B9A0(1, 0, 0) it walks 14 steps
//  over the tables 0x82AD70 (func_00102C58 operand) and 0x82AC90
//  (func_00102918 operand), 16 bytes a step: matrix at D_700036A0, handle
//  func_001CCF70(D_700036D0), four seeded randoms (seed * 37 + 11, bits
//  16..31 / 65535 + 0.0001) to 0x70003A30..3C, then by step:
//   0, 1 (flag bit 1): groups 0x82A810 / 0x82A8A0, their +0x80 word =
//    (unsigned)(48 * c), phases +0x1F0 / +0x1F4;
//   8, 9, 12, 13 (bit 2): groups 0x82AA50 / 0x82AAE0, 20 * b, phases
//    +0x1F8 / +0x1FC;
//   10, 11 (bit 2): groups 0x82AB70 / 0x82AC00, 10 * b, same phases;
//   others (bit 0 and handle != 0xFFFFFF): groups 0x82A930 / 0x82A9C0,
//    8 * a, phases +0x1F8 / +0x1FC plus the first two randoms wrapped
//    above 2.0 (kept at 0x70003A20 / 24), fourth packet value 1e-6.
//  Each packet is func_001CFB50(pkt, 0, D_700036A0, phase, random, 1.0,
//  0.1 or 1e-6, 0.0) queued by func_001CFBE0(h, 1, group, pkt, 1). After the
//  loop the four phases advance by 0.01 / 0.005 / 0.02 / 0.01, wrapping above
//  2.0. States 2 / 3: func_001AFC10.
// The float -> unsigned casts compile to calls of the runtime helper fptoui,
//  which is the boot ELF's 0x001281C0 (tools/overlay resolve the name).
// Divergence (two, all else equal): (1) mwcc 2.3.3 pads the two wrap join
//  labels of the default step to an 8-byte boundary (one nop each, +8 bytes);
//  the original has neither nop (docs/AREA21_OVERLAY.md "Loop label
//  padding"); (2) the integer temporaries of the random block use argument
//  registers two lower than the original's.
//  The second fog call's 1000000 and the 0.1 of steps 8 / 9 / 12 / 13 are
//  int locals converted to float (idiom-24 family) to reproduce the
//  original's constant set-up order.
extern unsigned char D_008101E4;
extern short D_0081024E;
extern float D_70003A20;
extern float D_70003A24;
extern float D_700036A0[];
extern float D_700036D0[];
extern char D_overlay_AREA21_0082A810[];
extern int D_overlay_AREA21_0082A890;
extern char D_overlay_AREA21_0082A8A0[];
extern int D_overlay_AREA21_0082A920;
extern char D_overlay_AREA21_0082A930[];
extern int D_overlay_AREA21_0082A9B0;
extern char D_overlay_AREA21_0082A9C0[];
extern int D_overlay_AREA21_0082AA40;
extern char D_overlay_AREA21_0082AA50[];
extern int D_overlay_AREA21_0082AAD0;
extern char D_overlay_AREA21_0082AAE0[];
extern int D_overlay_AREA21_0082AB60;
extern char D_overlay_AREA21_0082AB70[];
extern int D_overlay_AREA21_0082ABF0;
extern char D_overlay_AREA21_0082AC00[];
extern int D_overlay_AREA21_0082AC80;
extern float D_overlay_AREA21_0082AC90[];
extern float D_overlay_AREA21_0082AD70[];
extern void func_001029C0(void *m);
extern void func_00102C58(void *dst, void *a, void *b);
extern void func_00102918(void *a, void *b, void *c);
extern int func_00122BB8(void);
extern int func_001CCF70(void *p);
extern void func_001CFB50(void *p, int a1, void *a2, float f12, float f13, float f14, float f15, float f16);
extern void func_001CFBE0(int h, int a1, void *a2, void *a3, int t0);
extern void func_0021B9A0(int a, float f12, float f13);
extern void func_001AFC10(unsigned char *self);

void func_overlay_AREA21_00824370(unsigned char *self) {
    int pkt[24];
    float fa, fb, fc;
    float r0, r1, r2, r3;
    float x, y;
    float sa, sb, sc, sd;
    int h;
    int flags;
    float *w = (float *)(self + 0x1F0);
    int i;
    float *p;
    float *ma;
    float *mb;
    int seed;
    switch (self[4]) {
    case 0:
        for (i = 0, p = w; i < 4; i++, p++) {
            *p = (float)func_00122BB8() / 2147483648.0f;
        }
        ((int *)w)[4] = func_00122BB8();
        self[4] = 1;
    case 1:
        fa = 1.0f;
        flags = 7;
        fb = fa;
        fc = fa;
        if (D_008101E4 == 3) {
            switch (D_0081024E) {
            case 29:
            case 31:
                flags &= ~1;
                flags &= ~2;
                flags &= ~4;
                break;
            case 30:
                flags &= ~1;
                fc = 0.5f;
                fb = fc;
                break;
            case 32:
                fc = 0.75f;
                fb = fc;
                break;
            }
        } else {
            fc = 0.5f;
            fb = fc;
            fa = fc;
        }
        func_0021B9A0(2, 0.0f, 100000.0f);
        { int n = 1; float far = 1000000.0f / (float)n; func_0021B9A0(3, 0.0f, far); }
        ma = D_overlay_AREA21_0082AD70;
        seed = ((int *)w)[4];
        mb = D_overlay_AREA21_0082AC90;
        sa = 48.0f * fc;
        sb = 20.0f * fb;
        sc = 10.0f * fb;
        sd = 8.0f * fa;
        for (i = 0; i < 14; i++, ma += 4, mb += 4) {
            func_001029C0(D_700036A0);
            func_00102C58(D_700036A0, D_700036A0, ma);
            func_00102918(D_700036A0, D_700036A0, mb);
            h = func_001CCF70(D_700036D0);
            r0 = (float)((seed >> 16) & 0xFFFF);
            r0 = r0 / 65535.0f;
            r0 += 0.0001f;
            seed = seed * 37 + 11;
            *(float *)0x70003A30 = r0;
            r1 = (float)((seed >> 16) & 0xFFFF);
            r1 = r1 / 65535.0f;
            r1 += 0.0001f;
            seed = seed * 37 + 11;
            *(float *)0x70003A34 = r1;
            r2 = (float)((seed >> 16) & 0xFFFF);
            r2 = r2 / 65535.0f;
            r2 += 0.0001f;
            seed = seed * 37 + 11;
            *(float *)0x70003A38 = r2;
            r3 = (float)((seed >> 16) & 0xFFFF);
            r3 = r3 / 65535.0f;
            r3 += 0.0001f;
            seed = seed * 37 + 11;
            *(float *)0x70003A3C = r3;
            switch (i) {
            case 0:
            case 1:
                if (flags & 2) {
                    D_overlay_AREA21_0082A890 = (unsigned int)sa;
                    D_overlay_AREA21_0082A920 = (unsigned int)sa;
                    func_001CFB50(pkt, 0, D_700036A0, w[0], r0, 1.0f, 0.1f, 0.0f);
                    func_001CFBE0(h, 1, D_overlay_AREA21_0082A810, pkt, 1);
                    func_001CFB50(pkt, 0, D_700036A0, w[1], *(float *)0x70003A34, 1.0f, 0.1f, 0.0f);
                    func_001CFBE0(h, 1, D_overlay_AREA21_0082A8A0, pkt, 1);
                }
                break;
            case 8:
            case 9:
            case 12:
            case 13:
                if (flags & 4) {
                    D_overlay_AREA21_0082AAD0 = (unsigned int)sb;
                    D_overlay_AREA21_0082AB60 = (unsigned int)sb;
{ int t = 10; float e = 1.0f / (float)t;                     func_001CFB50(pkt, 0, D_700036A0, w[2], r0, 1.0f, e, 0.0f);
                    func_001CFBE0(h, 1, D_overlay_AREA21_0082AA50, pkt, 1); }
                    func_001CFB50(pkt, 0, D_700036A0, w[3], *(float *)0x70003A34, 1.0f, 0.1f, 0.0f);
                    func_001CFBE0(h, 1, D_overlay_AREA21_0082AAE0, pkt, 1);
                }
                break;
            case 10:
            case 11:
                if (flags & 4) {
                    D_overlay_AREA21_0082ABF0 = (unsigned int)sc;
                    D_overlay_AREA21_0082AC80 = (unsigned int)sc;
                    func_001CFB50(pkt, 0, D_700036A0, w[2], r0, 1.0f, 0.1f, 0.0f);
                    func_001CFBE0(h, 1, D_overlay_AREA21_0082AB70, pkt, 1);
                    func_001CFB50(pkt, 0, D_700036A0, w[3], *(float *)0x70003A34, 1.0f, 0.1f, 0.0f);
                    func_001CFBE0(h, 1, D_overlay_AREA21_0082AC00, pkt, 1);
                }
                break;
            default:
                if ((flags & 1) && h != 0xFFFFFF) {
                    D_70003A20 = w[2] + r0;
                    D_70003A24 = w[3] + r1;
                    x = D_70003A20;
                    if (!(x <= 2.0f)) {
                        x -= 1.0f;
                    }
                    D_70003A20 = x;
                    y = D_70003A24;
                    if (!(y <= 2.0f)) {
                        y -= 1.0f;
                    }
                    D_70003A24 = y;
                    D_overlay_AREA21_0082A9B0 = (unsigned int)sd;
                    D_overlay_AREA21_0082AA40 = (unsigned int)sd;
                    func_001CFB50(pkt, 0, D_700036A0, x, r2, 1.0f, 1e-6f, 0.0f);
                    func_001CFBE0(h, 1, D_overlay_AREA21_0082A930, pkt, 1);
                    func_001CFB50(pkt, 0, D_700036A0, D_70003A24, *(float *)0x70003A3C, 1.0f, 1e-6f, 0.0f);
                    func_001CFBE0(h, 1, D_overlay_AREA21_0082A9C0, pkt, 1);
                }
                break;
            }
        }
        func_0021B9A0(1, 0.0f, 0.0f);
        w[0] += 0.01f;
        if (!(w[0] <= 2.0f)) {
            w[0] -= 1.0f;
        }
        w[1] += 0.005f;
        if (!(w[1] <= 2.0f)) {
            w[1] -= 1.0f;
        }
        w[2] += 0.02f;
        if (!(w[2] <= 2.0f)) {
            w[2] -= 1.0f;
        }
        w[3] += 0.01f;
        if (!(w[3] <= 2.0f)) {
            w[3] -= 1.0f;
        }
        break;
    case 2:
    case 3:
        func_001AFC10(self);
        break;
    }
}
