// NEARMISS func_overlay_AREA21_00823B00 (99.33%, mwcc 2.3.3; linked from its splat .s)
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 0
// AREA21 overlay, runtime 0x00823B40 (splat/link name 00823B00; overlay code
//  is linked 0x40 below where it runs), 0x868 bytes. No static reference.
// Role: a three-variant packet / particle effect selected by the byte +0xD.
//  State 0: matrix at +0xD0 = identity rotated by +0xC0 and translated by
//  +0xB0; phase +0x1F0 = 0, +0x1F4 = func_00122BB8() / 2^31, seed +0x1F8.
//  State 1 by +0xD:
//   0: one packet, group 0x82A660, func_001CFB50(pkt, 0, +0xD0, phase,
//      random, 1.0, 0.1, 5.0); phase += 0.01, done (state 3) above 2.0.
//   1: ten particles a frame from the stored seed (seed * 37 + 11, bits
//      16..31 / 65535 + 0.0001). Spread (5, 0.2, 5, 1) at 0x700038A0 and two
//      size rows (2, 2.5, 3.5, 1) / (0, 0, 0, 1) at 0x700036A0. Per particle:
//      life = phase - 0.5 * random; outside 0..1 it is -1 (skipped), else
//      its fraction (float -> unsigned cast, the runtime helper fptoui = boot
//      ELF 0x001281C0). A random roll angle, a direction (cos a * 5,
//      cos b * 0.2, sin a * 5, 1) scaled by life, moved through the +0xD0
//      matrix (the y term gets 0 * life^2 added: a gravity slot set to 0).
//      Size = the first size row (func_00102948) up to life 0.5, after that
//      the two rows blended by (life - 0.5) / 0.5 and clamped to 0..255.
//      Draw: identity at 0x700036E0, roll, translate, three row scales,
//      func_001CA7B0(0x70003710, 10.0); if that handle is not negative the
//      colour +0x80..+0x8C times (1 - life) goes to func_001C7900(m, colour,
//      0x3F5, 0) and func_001CA940(handle, func_001C6120(D_0028A56C, 6)).
//      phase += 0.015, done above 1.5.
//   2: one packet like variant 0 with (1.0, 1e-6, 3.0): group 0x82A6F0 and
//      phase += 0.025 when +0x38 == 1, else group 0x82A780 and += 0.015;
//      done above 1.2.
//  States 2 / 3: func_001AFC10.
// Inline VU0 asm (user-approved 2026-10-28 for the VU0 class, incl. the
//  float-to-GPR move before a VU0 transfer): one instruction per statement.
// Divergence (one, all else equal, same size): wherever the fptoui call can
//  be reached without another call in between (function entry, the second
//  switch, the constant stores, the first random, both VU0 helpers) the
//  original keeps its integer temporaries out of the first two argument
//  registers; mwcc 2.3.3 uses them (34 rows: registers, and the entry
//  copy of the parameter scheduled one instruction earlier). See
//  docs/AREA21_OVERLAY.md "fptoui and the first two argument registers".
extern int D_0028A56C;
extern float D_700036A0[];
extern float D_700038A0[];
extern float D_70003A20;
extern float D_70003A24;
extern float D_700036E0[];
extern float D_700036F0[];
extern float D_70003700[];
extern float D_70003710[];
extern float D_700038B0[];
extern float D_700038C0[];
extern float D_700038D0[];
extern char D_overlay_AREA21_0082A660[];
extern char D_overlay_AREA21_0082A6F0[];
extern char D_overlay_AREA21_0082A780[];
extern void func_001029C0(void *m);
extern void func_00102C58(void *dst, void *a, void *b);
extern void func_00102918(void *a, void *b, void *c);
extern void func_00102900(void *dst, void *src, float k);
extern void func_00102948(void *dst, void *src);
extern void func_00102BB0(void *dst, void *src, float a);
extern float func_0011DE90(float a);
extern float func_0011E2A8(float a);
extern int func_00122BB8(void);
extern int func_001CCF70(void *p);
extern void func_001CFB50(void *p, int a1, void *a2, float f12, float f13, float f14, float f15, float f16);
extern void func_001CFBE0(int h, int a1, void *a2, void *a3, int t0);
extern int func_001CA7B0(void *m, float r);
extern void func_001C7900(void *m, void *c, int id, int a3);
extern int func_001C6120(int set, int id);
extern void func_001CA940(int h, int v);
extern void func_001AFC10(unsigned char *self);

/* dst = m * (src.xyz * s, src.w), then dst.y += g * s * s */
static inline void vu0_place(float *dst0, float g0, float *src0, float s, void *m0)
{
    float *dst = dst0;
    float g = g0;
    float *src = src0;
    void *m = m0;
    asm("lqc2 vf1, 0x0(%0)" : : "r"(src));
    asm("lqc2 vf28, 0x0(%0)" : : "r"(m));
    asm("lqc2 vf29, 0x10(%0)" : : "r"(m));
    asm("lqc2 vf30, 0x20(%0)" : : "r"(m));
    asm("lqc2 vf31, 0x30(%0)" : : "r"(m));
    asm("mfc1 $8, %0" : : "f"(s));
    asm("qmtc2.ni $8, vf2");
    asm("mfc1 $9, %0" : : "f"(g));
    asm("qmtc2.ni $9, vf3");
    asm("vmulx.xyz vf1, vf1, vf2x");
    asm("vmulx.x vf2, vf2, vf2x");
    asm("vmulx.x vf3, vf3, vf2x");
    asm("vmulax.xyzw ACC, vf28, vf1x");
    asm("vmadday.xyzw ACC, vf29, vf1y");
    asm("vmaddaz.xyzw ACC, vf30, vf1z");
    asm("vmaddw.xyzw vf1, vf31, vf0w");
    asm("vaddx.y vf1, vf1, vf3x");
    asm("sqc2 vf1, 0x0(%0)" : : "r"(dst) : "memory");
}

/* dst = clamp(ab[0] + (ab[1] - ab[0]) * k.x, 0, k.y) per component */
static inline void vu0_lerp_clamp(float *dst0, float *ab0, float *k0)
{
    float *dst = dst0;
    float *ab = ab0;
    float *k = k0;
    asm("lqc2 vf28, 0x0(%0)" : : "r"(ab));
    asm("lqc2 vf29, 0x10(%0)" : : "r"(ab));
    asm("lqc2 vf30, 0x0(%0)" : : "r"(k));
    asm("vsub.xyzw vf1, vf29, vf28");
    asm("vmulx.xyzw vf1, vf1, vf30x");
    asm("vadd.xyzw vf1, vf1, vf28");
    asm("vmaxx.xyzw vf1, vf1, vf0x");
    asm("vminiy.xyzw vf1, vf1, vf30y");
    asm("sqc2 vf1, 0x0(%0)" : : "r"(dst) : "memory");
}

void func_overlay_AREA21_00823B00(unsigned char *self) {
    int pkt[24];
    float k[4];
    int i;
    int seed;
    int h2;
    float *w = (float *)(self + 0x1F0);
    float t, b, a, q;
    float r0, r1, r2, r3;
    switch (self[4]) {
    case 0:
        func_001029C0(self + 0xD0);
        func_00102C58(self + 0xD0, self + 0xD0, self + 0xC0);
        func_00102918(self + 0xD0, self + 0xD0, self + 0xB0);
        w[0] = 0.0f;
        w[1] = (float)func_00122BB8() / 2147483648.0f;
        ((int *)w)[2] = func_00122BB8();
        self[4] = 1;
    case 1:
        switch (self[0xD]) {
        case 0:
            i = func_001CCF70(self + 0x100);
            func_001CFB50(pkt, 0, self + 0xD0, w[0], w[1], 1.0f, 0.1f, 5.0f);
            func_001CFBE0(i, 1, D_overlay_AREA21_0082A660, pkt, 0);
            w[0] += 0.01f;
            if (w[0] > 2.0f) {
                self[4] = 3;
            }
            break;
        case 1:
            D_700038A0[0] = 5.0f;
            D_700038A0[1] = 0.2f;
            D_700038A0[2] = 5.0f;
            D_700038A0[3] = 1.0f;
            D_700036A0[0] = 2.0f;
            D_700036A0[1] = 2.5f;
            D_700036A0[2] = 3.5f;
            D_700036A0[3] = 1.0f;
            D_700036A0[4 + 0] = 0.0f;
            D_700036A0[4 + 1] = 0.0f;
            D_700036A0[4 + 2] = 0.0f;
            D_700036A0[4 + 3] = 1.0f;
            seed = ((int *)w)[2];
            for (i = 0; i < 10; i++) {
                r0 = (float)((seed >> 16) & 0xFFFF);
                r0 = r0 / 65535.0f;
                r0 += 0.0001f;
                seed = seed * 37 + 11;
                t = w[0] - 0.5f * r0;
                if (t < 0.0f || t > 1.0f) {
                    t = -1.0f;
                } else {
                    t -= (float)(int)(unsigned int)t;
                }
                r1 = (float)((seed >> 16) & 0xFFFF);
                r1 = r1 / 65535.0f;
                r1 += 0.0001f;
                seed = seed * 37 + 11;
                D_70003A24 = 3.1415927f * (360.0f * r1 - 180.0f) / 180.0f;
                r2 = (float)((seed >> 16) & 0xFFFF);
                r2 = r2 / 65535.0f;
                r2 += 0.0001f;
                seed = seed * 37 + 11;
                a = 6.2831855f * r2 - 3.1415927f;
                D_70003A20 = t;
                r3 = (float)((seed >> 16) & 0xFFFF);
                r3 = r3 / 65535.0f;
                r3 += 0.0001f;
                seed = seed * 37 + 11;
                b = 0.5f * (3.1415927f * r3);
                D_700038B0[0] = D_700038A0[0] * func_0011DE90(a);
                D_700038B0[1] = D_700038A0[1] * func_0011DE90(b);
                D_700038B0[2] = D_700038A0[2] * func_0011E2A8(a);
                D_700038B0[3] = 1.0f;
                vu0_place(D_700038B0, 0.0f, D_700038B0, D_70003A20, self + 0xD0);
                if (D_70003A20 > 0.5f) {
                    k[0] = (D_70003A20 - 0.5f) / 0.5f;
                    k[1] = 255.0f;
                    vu0_lerp_clamp(D_700038C0, D_700036A0, k);
                } else {
                    func_00102948(D_700038C0, D_700036A0);
                }
                if (D_70003A20 < 0.0f) {
                    continue;
                }
                func_001029C0(D_700036E0);
                func_00102BB0(D_700036E0, D_700036E0, D_70003A24);
                func_00102918(D_700036E0, D_700036E0, D_700038B0);
                func_00102900(D_700036E0, D_700036E0, D_700038C0[0]);
                func_00102900(D_700036F0, D_700036F0, D_700038C0[1]);
                func_00102900(D_70003700, D_70003700, D_700038C0[2]);
                h2 = func_001CA7B0(D_70003710, 10.0f);
                if (h2 >= 0) {
                    q = 1.0f - D_70003A20;
                    D_700038D0[0] = *(float *)(self + 0x80) * q;
                    D_700038D0[1] = *(float *)(self + 0x84) * q;
                    D_700038D0[2] = *(float *)(self + 0x88) * q;
                    D_700038D0[3] = *(float *)(self + 0x8C) * q;
                    func_001C7900(D_700036E0, D_700038D0, 0x3F5, 0);
                    func_001CA940(h2, func_001C6120(D_0028A56C, 6));
                }
            }
            w[0] += 0.015f;
            if (w[0] > 1.5f) {
                self[4] = 3;
            }
            break;
        case 2:
            if (*(int *)(self + 0x38) == 1) {
                i = func_001CCF70(self + 0x100);
                func_001CFB50(pkt, 0, self + 0xD0, w[0], w[1], 1.0f, 0.000001f, 3.0f);
                func_001CFBE0(i, 1, D_overlay_AREA21_0082A6F0, pkt, 0);
                w[0] += 0.025f;
                if (w[0] > 1.2f) {
                    self[4] = 3;
                }
            } else {
                i = func_001CCF70(self + 0x100);
                func_001CFB50(pkt, 0, self + 0xD0, w[0], w[1], 1.0f, 0.000001f, 3.0f);
                func_001CFBE0(i, 1, D_overlay_AREA21_0082A780, pkt, 0);
                w[0] += 0.015f;
                if (w[0] > 1.2f) {
                    self[4] = 3;
                }
            }
            break;
        }
        break;
    case 2:
    case 3:
        func_001AFC10(self);
        break;
    }
}
