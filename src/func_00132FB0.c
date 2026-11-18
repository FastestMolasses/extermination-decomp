// func_00132FB0: byte-matched (objdiff 100%), readable C (lane MATCH-6, 2026-11-17; was a NEARMISS at 98.98).
// Levers, in the scratch-vector copy: the second vector's first word goes through a local
// read `volatile` and declared after the lift local (float colouring rule: it is coloured
// after the lift value and takes the next register), and the lift add uses an int-staged
// 10.0 (`int k = 10; ... t1 + (float)k`), which gives (value, constant) with the sum in
// the constant's register.
// Earlier fixes read from the original: one shared "return 1" tail (if / else-if / else
// chain); the failure cases jump to one shared clip-reset tail (goto fail); the state-byte
// tests are separate equality tests; the 3-or-1 roll mask reuses `flags`; the second
// scratch vector's y offset is `+= 40.0f`.
//
// SEMANTICS (same family as func_001416D0/func_0012F6C0: seeds scratch vec at 0x700038A0, calls
// func_001B2B10/func_001028B8/func_001B2BF0(pi/4) to get a flags bitmask, branches on
// flags&1/flags&4 into anim-clip selection via func_00122BB8/func_001B3580/func_001B37D0, ...
//
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 0

extern void func_001B2B10(void *a, void *b, void *c);
extern void func_001028B8(void *a, void *b, void *c);
extern int func_001B2BF0(char *, int *, int *, float);
extern int func_00122BB8(void);
extern float func_001B3580(char *, float *);
extern float func_001B37D0(char *, float, float);
extern int func_0019A570(void *a, void *b, int c, int d);
extern int func_0019AD00(char *, void *, int);

extern int D_700038A0;
extern int D_700038B0;
extern int D_700038D0;
extern unsigned char D_00810700;

int func_00132FB0(char *arg0, char *arg1) {
    float sp40[4];
    int flags;
    char *p;

    *(int *)0x700038A0 = 0;
    *(int *)0x700038A4 = 0x40400000;
    *(int *)0x700038A8 = 0x41200000;
    *(int *)0x700038AC = 0x3F800000;
    func_001B2B10(arg0, &D_700038A0, &D_700038A0);
    func_001028B8(&D_700038A0, &D_700038A0, arg0 + 0xB0);
    flags = func_001B2BF0(arg0, &D_700038A0, &D_700038D0, 0.7853981852531433f);
    if (!(flags & 1)) {
        if (flags & 4) {
            arg1[0x63] = 0;
            arg1[0x62] = (func_00122BB8() >> 8 & 0x1F) + 1;
            p = *(char **)0x700031D0;
            sp40[0] = *(float *)(p + 0x24);
            sp40[1] = *(float *)(p + 0x28);
            sp40[2] = *(float *)(p + 0x2C);
            sp40[3] = 1.0f;
            *(float *)(arg1 + 0x30) = func_001B3580(arg0, sp40);
        } else {
            arg1[0x62] = func_00122BB8() >> 5 & 7;
            *(float *)(arg1 + 0x30) = func_001B37D0(arg0, 10.0f, 15.0f);
        }
    } else if (flags & 4) {
        p = *(char **)0x700031D0;
        sp40[0] = *(float *)(p + 0x24);
        sp40[1] = *(float *)(p + 0x28);
        sp40[2] = *(float *)(p + 0x2C);
        sp40[3] = 1.0f;
        if (D_00810700 == 7) goto fail;
        if (D_00810700 == 8) goto fail;
        if (D_00810700 == 0x10) goto fail;
        if (D_00810700 == 0x12) goto fail;
        if (D_00810700 == 0x13) goto fail;
        if (15.0f + *(float *)(arg0 + 0xB4) < *(float *)0x700038D0) goto fail;
        if (*(unsigned char *)(arg1 + 0x61) != 0) goto fail;
        if (*(unsigned char *)(arg0 + 0xD) & 2) goto fail;
        if (*(unsigned char *)(p + 0x1A) == 0x46) goto fail;
        if (*(unsigned short *)(arg1 + 0x56) != 0) {
            flags = 3;
        } else {
            flags = 1;
        }
        if (flags & (func_00122BB8() >> 14)) {
            float t1; int k = 10; float c0;
            *(float *)0x700038A0 = *(float *)(arg0 + 0xB0);
            *(float *)0x700038A4 = *(float *)(arg0 + 0xB4);
            *(float *)0x700038A8 = *(float *)(arg0 + 0xB8);
            *(float *)0x700038AC = *(float *)(arg0 + 0xBC);
            t1 = *(float *)0x700038A4;
            c0 = *(volatile float *)(arg0 + 0xB0);
            *(float *)0x700038B0 = c0;
            *(float *)0x700038B4 = *(float *)(arg0 + 0xB4);
            *(float *)0x700038B8 = *(float *)(arg0 + 0xB8);
            *(float *)0x700038BC = *(float *)(arg0 + 0xBC);
            *(float *)0x700038A4 = t1 + (float)k;
            *(int *)0x700038AC = 0x3F800000;
            *(float *)0x700038B4 += 40.0f;
            *(int *)0x700038BC = 0x3F800000;
            if (func_0019A570(&D_700038A0, &D_700038B0, 6, 0) == 0) {
                *(int *)0x700038A0 = 0;
                *(float *)0x700038A4 = 15.5f;
                *(int *)0x700038A8 = 0x41200000;
                *(int *)0x700038AC = 0x3F800000;
                func_001B2B10(arg0, &D_700038A0, &D_700038A0);
                func_001028B8(&D_700038A0, &D_700038A0, arg0 + 0xB0);
                if (func_0019AD00(arg0, &D_700038A0, 7) == 0) {
                    arg0[5] = 3;
                    arg0[6] = 0;
                    return 2;
                }
            }
        }
    fail:
        arg1[0x63] = 0;
        arg1[0x62] = (func_00122BB8() >> 8 & 0x1F) + 1;
        *(float *)(arg1 + 0x30) = func_001B3580(arg0, sp40);
    } else {
        if (*(float *)(arg0 + 0xB4) - 15.0f < *(float *)0x700038D0) {
            return 0;
        }
        arg1[0x62] = func_00122BB8() >> 9 & 7;
        *(float *)(arg1 + 0x30) = func_001B37D0(arg0, 10.0f, 15.0f);
    }
    return 1;
}
