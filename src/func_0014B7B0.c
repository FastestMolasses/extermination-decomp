// func_0014B7B0: byte-matched (objdiff 100%), readable C (lane MATCH-5, 2026-11-17; was a NEARMISS at 99.86).
// Levers in the probe-start lift (the float colouring rule, docs/fanout/MATCHING_GUIDE.md
// "Lane MATCH-5 levers"): the first word of the second-vector copy goes through a local
// `bx` read volatile and declared after `a4`, so both are variables coloured in declaration
// order (as a plain copy its temporary was coloured before `a4`); the 10.0 is an int local
// converted to float, which gives the add the value as first operand and the sum in the
// constant's register.
// Earlier fixes (2026-10-27): each result path stores its speed into out+0x44 itself before
// the shared "return 1"; the probe-end lift is a compound `*(0x700038B4) += 40.0f`; the
// probe-start lift reads 0x700038A4 into a local before the second-vector copy.
//
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 0

extern void func_001B2B10(void *self, void *a, void *b);
extern void func_001028B8(void *a, void *b, void *c);
extern int func_001B2BF0(void *self, void *a, void *b, float r);
extern float func_001B3580(void *self, float *v);
extern float func_001B37D0(void *self, float a, float b);
extern int func_00122BB8(void);
extern int func_0019A570(void *a, void *b, int c, int d);
extern int func_0019AD00(void *self, void *a, int n);

extern int D_700038A0;
extern int D_700038B0;
extern float D_700038D0;

typedef struct Ent {
    char pad0[0x1A];
    unsigned char f1A;
    char pad1B[9];
    float f24, f28, f2C;
} Ent;

typedef struct Self {
    char padB0_start[0xB0];
    float posB0, posB4, posB8, posBC;
} Self;

int func_0014B7B0(Self *self, char *out) {
    float sp30[4];
    Ent *e;
    int flags;

    *(volatile int *)0x700038A0 = 0;
    *(volatile float *)0x700038A4 = 3.0f;
    *(volatile float *)0x700038A8 = 10.0f;
    *(volatile float *)0x700038AC = 1.0f;
    func_001B2B10(self, &D_700038A0, &D_700038A0);
    func_001028B8(&D_700038A0, &D_700038A0, &self->posB0);
    flags = func_001B2BF0(self, &D_700038A0, &D_700038D0, 0.7853982f);

    if (!(flags & 1)) {
        if (flags & 4) {
            e = *(Ent **)0x700031D0;
            sp30[0] = e->f24; sp30[1] = e->f28; sp30[2] = e->f2C;
            sp30[3] = 1.0f;
            *(float *)(out + 0x44) = func_001B3580(self, sp30);
        } else {
            *(float *)(out + 0x44) = func_001B37D0(self, 10.0f, 45.0f);
        }
        goto block_18;
    }

    if (flags & 4) {
        e = *(Ent **)0x700031D0;
        sp30[0] = e->f24; sp30[1] = e->f28; sp30[2] = e->f2C;
        sp30[3] = 1.0f;
        if (!((15.0f + self->posB4) < D_700038D0)) {
            if (e->f1A != 0x46 && ((func_00122BB8() >> 14) & 3)) {
                float a4, bx;
                int k = 10;
                *(volatile float *)0x700038A0 = self->posB0;
                *(volatile float *)0x700038A4 = self->posB4;
                *(volatile float *)0x700038A8 = self->posB8;
                *(volatile float *)0x700038AC = self->posBC;
                a4 = *(volatile float *)0x700038A4;
                bx = *(volatile float *)&self->posB0;
                *(volatile float *)0x700038B0 = bx;
                *(volatile float *)0x700038B4 = self->posB4;
                *(volatile float *)0x700038B8 = self->posB8;
                *(volatile float *)0x700038BC = self->posBC;
                *(volatile float *)0x700038A4 = a4 + (float)k;
                *(volatile float *)0x700038AC = 1.0f;
                *(volatile float *)0x700038B4 += 40.0f;
                *(volatile float *)0x700038BC = 1.0f;
                if (func_0019A570(&D_700038A0, &D_700038B0, 6, 0) == 0) {
                    *(volatile int *)0x700038A0 = 0;
                    *(volatile float *)0x700038A4 = 15.5f;
                    *(volatile float *)0x700038A8 = 10.0f;
                    *(volatile float *)0x700038AC = 1.0f;
                    func_001B2B10(self, &D_700038A0, &D_700038A0);
                    func_001028B8(&D_700038A0, &D_700038A0, &self->posB0);
                    if (func_0019AD00(self, &D_700038A0, 7) == 0) {
                        *((unsigned char *)self + 5) = 3;
                        *((unsigned char *)self + 6) = 0;
                        return 2;
                    }
                }
            }
            goto block_13;
        }
    block_13:
        *(float *)(out + 0x44) = func_001B3580(self, sp30);
        goto block_18;
    }

    if ((self->posB4 - 45.0f) < D_700038D0) {
        return 0;
    }
    *(float *)(out + 0x44) = func_001B37D0(self, 10.0f, 45.0f);
block_18:
    return 1;
}
