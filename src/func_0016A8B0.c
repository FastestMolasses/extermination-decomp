// func_0016A8B0: byte-matched (objdiff 100%), readable C (lane MATCH-7, 2026-11-17; was a NEARMISS at 94.06).
// Levers (lane MATCH-7, one batch of 256):
//  - in five of the eight anim_clip_arbiter calls the 1.0 speed is an int local converted
//    into a float local (`int t = 1; float e = (float)t;`, MATCH-6's int-staged constant),
//    which sets the constant up before the self+0x28 frame load; the other three keep the
//    literal. Which calls take which form was enumerated (2^8 variants, one container run).
//
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 0

extern int anim_clip_arbiter(char *p, int clip, float speed, float f);
extern float func_0011DE90(float);
extern float func_001B1470(float);
extern void func_001029C0(void *a0);
extern void func_00102B08(void *a0, void *a1, float f12);
extern void func_00102BB0(void *a0, void *a1, float f12);
extern void func_00102918(void *a0, void *a1, char *a2);
extern void func_001026A0(void *a0, void *a1, void *a2);

extern float D_00248640[];
extern int D_700036A0;
extern int D_700038A0;

void func_0016A8B0(char *self) {
    if (*(short *)(self + 0x28) == 0) {
        if (*(int *)(self + 0x24C) == 0) {
            unsigned char lo = *(unsigned char *)(self + 0x25C);
            unsigned char hi = *(unsigned char *)(self + 0x23F);
            if (lo < hi) {
                *(unsigned char *)(self + 0x25C) = lo + 1;
            } else if (hi < lo) {
                *(unsigned char *)(self + 0x25C) = lo - 1;
            }
        } else {
            unsigned char v = *(unsigned char *)(self + 0x25C);
            if (v != 0) {
                *(unsigned char *)(self + 0x25C) = v - 1;
            }
        }
    }

    *(float *)(self + 0xC0) +=
        D_00248640[*(unsigned char *)(self + 0x25C)] * func_0011DE90(*(float *)(self + 0x38));
    *(float *)(self + 0xC0) = func_001B1470(*(float *)(self + 0xC0));
    *(float *)(self + 0x38) += 0.06283186f;
    *(float *)(self + 0x38) = func_001B1470(*(float *)(self + 0x38));

    func_001029C0(&D_700036A0);
    func_00102B08(&D_700036A0, &D_700036A0, *(float *)(self + 0xC0));
    func_00102BB0(&D_700036A0, &D_700036A0, *(float *)(self + 0xC4));
    func_00102918(&D_700036A0, &D_700036A0, self + 0x290);

    *(volatile int *)0x700038A0 = 0;
    *(volatile float *)0x700038A4 = -21.0f;
    *(volatile int *)0x700038A8 = 0;
    *(volatile float *)0x700038AC = 1.0f;
    func_001026A0(self + 0xB0, &D_700036A0, &D_700038A0);

    {
        switch (*(unsigned short *)(self + 0x2E)) {
        case 0:
            if (*(unsigned char *)(self + 0x25C) == 3) {
                {
                    int t = 1;
                    float e = (float)t;
                    anim_clip_arbiter(self, 0xDA, e, (float) *(short *)(self + 0x28));
                }
            } else {
                anim_clip_arbiter(self, 0xD8, 1.0f, (float) *(short *)(self + 0x28));
            }
            if (*(short *)(self + 0x28) >= 0x18) {
                *(unsigned short *)(self + 0x2E) = *(unsigned short *)(self + 0x2E) + 1;
            } else {
                *(short *)(self + 0x28) = *(short *)(self + 0x28) + 1;
            }
            break;
        case 1:
            if (*(unsigned char *)(self + 0x25C) == 3) {
                anim_clip_arbiter(self, 0xDA, 1.0f, (float) *(short *)(self + 0x28));
            } else {
                {
                    int t = 1;
                    float e = (float)t;
                    anim_clip_arbiter(self, 0xD8, e, (float) *(short *)(self + 0x28));
                }
            }
            if (*(short *)(self + 0x28) == 0) {
                *(unsigned short *)(self + 0x2E) = *(unsigned short *)(self + 0x2E) + 1;
            } else {
                *(short *)(self + 0x28) = *(short *)(self + 0x28) - 1;
            }
            break;
        case 2:
            if (*(unsigned char *)(self + 0x25C) == 3) {
                {
                    int t = 1;
                    float e = (float)t;
                    anim_clip_arbiter(self, 0xDB, e, (float) *(short *)(self + 0x28));
                }
            } else {
                {
                    int t = 1;
                    float e = (float)t;
                    anim_clip_arbiter(self, 0xD9, e, (float) *(short *)(self + 0x28));
                }
            }
            if (*(short *)(self + 0x28) >= 0x18) {
                *(unsigned short *)(self + 0x2E) = *(unsigned short *)(self + 0x2E) + 1;
            } else {
                *(short *)(self + 0x28) = *(short *)(self + 0x28) + 1;
            }
            break;
        case 3:
            if (*(unsigned char *)(self + 0x25C) == 3) {
                anim_clip_arbiter(self, 0xDB, 1.0f, (float) *(short *)(self + 0x28));
            } else {
                {
                    int t = 1;
                    float e = (float)t;
                    anim_clip_arbiter(self, 0xD9, e, (float) *(short *)(self + 0x28));
                }
            }
            if (*(short *)(self + 0x28) == 0) {
                *(unsigned short *)(self + 0x2E) = 0;
            } else {
                *(short *)(self + 0x28) = *(short *)(self + 0x28) - 1;
            }
            break;
        }
    }
}
