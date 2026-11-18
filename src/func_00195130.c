// func_00195130: byte-matched (objdiff 100%), readable C (lane MATCH-4, 2026-11-17; was a 99.99% NEARMISS).
// The last residual was the constant order of one func_00192010 call (the first arm of
// sub-states 6..9 sets 10.0 up before 25.0): its 10.0 is an int local converted to
// float (idiom-24 family), as the original's order needs; the other calls pass literals.
//
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 0
// SPAD: 0x70003A24

// Matching wave 2026-10-27 (88.48 -> 99.99), fixes read from the original instructions:
// - The scratchpad word 0x70003A24 (area-8 height offset) is its own relocated
//   extern D_70003A24 (// SPAD:, idiom-32); with it the area-8 sum gets the
//   original's float registers.
// - func_00193D90 takes (cam, target): state 2 passes no third argument; func_823FE0
//   takes no argument (the target sets no $a0 for it).
// - Area 6: the clamp constant is -598.9 (not -598.4), and the "handled" flag is set
//   after the func_0018C4B0 test on both paths.
// - Area 4: one 11.5 store shared by both failing tests (a single && condition).
// - Area 8 default arm: the 131.1 equality test keeps 131.1/182.5 on the equal side;
//   the -20 limit case stores 0.5 * (t - lim), not 0.5 * t; 11.0 is added in each arm.
// - Sub-states 6..9: the "far" arm (d < 25 or the A8/A4 test) is the first arm; the
//   entity X/Z are read once into locals and reused by the second distance; every
//   clamp tests the upper bound first.
// - Area 0x11 compares are written constant-first; area 0xD tests D_00810702 > 7;
//   area 4 sub-state 2 ORs the two step results into a local.
// - The 0x14/0x15 sub-state test reads the field in each comparison (no range check).

// Calls corrected, decomp2 lane round 4 (88.24 -> 88.48), from the original
// instructions and the callee definitions: func_00194DB0(arg0, arg1) and
// func_0022FCA0(arg0, arg1) take two arguments (the target sets $a0 / $a1
// only; the old C also passed 8), and func_0011DF78 is fabs of one float
// (the old C also passed arg0). (The earlier claim that func_823FE0 keeps
// arg0 was wrong: with no argument the compiler emits exactly the original's
// call; see above.)
//
// Per-area camera/target driver: arg0 = camera state, arg1 = tracked entity.
// Dispatches on the outer state byte arg0[1], then on the global area id
// D_00810700, then on the entity's sub-state *(int*)(arg1+0x230).
// var_s0 is the "handled" result forwarded to func_00193EB0 at the end.
// NOTE: mwcc places a switch's `default:` body right after the compare chain
// when `default:` is written FIRST - that ordering is load-bearing here.

extern void func_001916C0(void *p, void *e, int a);
extern void func_001921D0();
extern void func_00193D90(void *p, void *e);
extern void func_00191210();
extern void func_00193EB0(void *p, void *e, int a);
extern int func_001944B0(void *p, void *e, int a);
extern int func_00194D10(void *p, void *e, int a);
extern void func_00194DB0(void *p, void *e);
extern void func_0018D7B0(void *p, int a);
extern int func_0018C4B0(float *d, float a, float b);
extern int func_0018C6A0(void *src, float *d, float f);
extern void func_00191D40(void *p, float a, float b);
extern void func_00192010(void *p, float a, float b, float c);
extern float func_0011DF78(float f);
extern void func_00102948(void *a, void *b);
extern int func_00230230(void *p, void *e);
extern int func_823FE0(void);
extern void func_0022FCA0(void *p, void *e);
extern void func_001AEDE0(int a, int b);
extern float D_70003A24;
extern float D_008105D0;
extern float D_008105D4;
extern float D_008105D8;
extern float D_0081069C;
extern unsigned char D_008106F2;
extern unsigned char D_00810700;
extern unsigned char D_00810701;
extern unsigned char D_00810702;
extern unsigned char D_00810803;

void func_00195130(unsigned char *arg0, unsigned char *arg1) {
    unsigned char st;
    unsigned char sub;
    int var_s0;
    int v;
    float lim;
    float t;
    float var_f1;
    float d;
    float x;
    float z;
    short cnt;

    st = arg0[1];
    var_s0 = 0;
    switch (st) {
    case 0:
        arg0[1] = st + 1;
        arg0[2] = 0;
        arg0[3] = 0;
        *(short *)(arg0 + 8) = 0;
        /* fallthrough */
    case 1:
        func_001916C0(arg0, arg1, 0);
        switch (D_00810700) {
        case 0:
            v = *(int *)(arg1 + 0x230);
            if (*(int *)(arg1 + 0x230) == 0x14 || *(int *)(arg1 + 0x230) == 0x15) {
                *(float *)(arg0 + 0x94) = -10.0f - *(float *)(arg0 + 0xC);
            }
            if (D_00810701 == 2 && D_00810803 == 3) {
                *(float *)(arg0 + 0x94) = 0.0f;
                func_00194DB0(arg0, arg1);
                var_s0 = 2;
            }
            break;
        case 4:
            if (*(char *)(arg0 + 0x6D) != 0) {
                if (!(*(float *)(arg1 + 0xA8) <= 360.0f) && !(*(float *)(arg1 + 0xA4) <= 54.0f)) {
                    *(float *)(arg0 + 0x98) = 0.0f;
                } else {
                    *(float *)(arg0 + 0x98) = 11.5f;
                }
            }
            break;
        case 6:
            if (func_001944B0(arg0, arg1, 0) != 0) {
                var_s0 = 1;
            } else if (func_00194D10(arg0, arg1, 2) != 0) {
                func_0018D7B0(arg0, 5);
                *(float *)(arg0 + 0x14) = 90.0f;
                if (func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.7f) != 0) {
                    *(float *)(arg0 + 0x10) = -367.7f;
                    *(float *)(arg0 + 0x18) = -598.9f;
                    func_0018C6A0(arg0 + 0x10, &D_008105D0, 0.7f);
                }
                var_s0 = 1;
            }
            break;
        case 8:
            if (D_00810701 == 2) {
                if (func_001944B0(arg0, arg1, 8) != 0) {
                    var_s0 = 1;
                }
            } else if (D_00810701 == 3) {
                switch (*(int *)(arg1 + 0x230)) {
                default:
                    if (*(float *)(arg1 + 0xA4) < 217.1f) {
                        if (*(float *)(arg1 + 0xA0) < 145.3f && *(float *)(arg1 + 0xA8) < 163.0f) {
                            *(float *)(arg0 + 0x10) = 131.1f;
                            *(float *)(arg0 + 0x18) = 182.5f;
                        } else if (!(*(float *)(arg1 + 0xA8) < 163.0f)) {
                            if (*(float *)(arg0 + 0x10) == 131.1f) {
                                *(float *)(arg0 + 0x10) = 131.1f;
                                *(float *)(arg0 + 0x18) = 182.5f;
                            } else {
                                *(float *)(arg0 + 0x10) = 167.8f;
                                *(float *)(arg0 + 0x18) = 180.9f;
                            }
                        } else {
                            *(float *)(arg0 + 0x10) = 167.8f;
                            *(float *)(arg0 + 0x18) = 180.9f;
                        }
                        if (*(float *)(arg0 + 0x64) == -46.8f) {
                            lim = -20.0f;
                        } else {
                            lim = -10.0f;
                        }
                        t = D_0081069C - func_0011DF78(*(float *)(arg0 + 0xC));
                        *(float *)0x70003A20 = t;
                        if (t < lim) {
                            if (lim == -20.0f) {
                                D_70003A24 = 0.5f * (t - lim);
                            } else {
                                D_70003A24 = t - lim;
                                if (t - lim < -10.0f) {
                                    D_70003A24 = -10.0f;
                                }
                            }
                            var_f1 = 11.0f + (*(float *)(arg0 + 0x8C) + (*(float *)(arg1 + 0xA4) + (*(float *)(arg0 + 0x5C) - D_70003A24)));
                        } else {
                            var_f1 = 11.0f + (*(float *)(arg0 + 0x8C) + (*(float *)(arg0 + 0x5C) + *(float *)(arg1 + 0xA4)));
                        }
                        func_00191D40(arg0, var_f1, 4.0f);
                        func_0018D7B0(arg0, 5);
                        func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.8f);
                        var_s0 = 2;
                        D_008105D0 = *(float *)(arg0 + 0x10);
                        D_008105D8 = *(float *)(arg0 + 0x18);
                    }
                    break;
                case 10:
                    if (!(*(float *)(arg1 + 0xA8) <= 150.0f) && !(*(float *)(arg1 + 0xA4) <= 230.0f)) {
                        if (!(*(float *)(arg1 + 0xA8) <= 168.0f)) {
                            *(float *)(arg0 + 0x10) = 131.7f;
                            *(float *)(arg0 + 0x18) = 205.2f;
                            *(float *)(arg0 + 0x14) = 287.2f;
                            D_008105D4 = 287.2f;
                            D_008105D0 = *(float *)(arg0 + 0x10);
                            D_008105D8 = *(float *)(arg0 + 0x18);
                        } else {
                            *(float *)(arg0 + 0x10) = 148.6f;
                            *(float *)(arg0 + 0x18) = 129.2f;
                            if (!(*(float *)(arg0 + 0x14) <= 282.4f)) {
                                *(float *)(arg0 + 0x14) = 282.4f;
                                D_008105D4 = 282.4f;
                            }
                            D_008105D0 = *(float *)(arg0 + 0x10);
                            D_008105D8 = *(float *)(arg0 + 0x18);
                            func_00192010(arg0, *(float *)(arg0 + 0x8C) + (*(float *)(arg0 + 0x5C) + *(float *)(arg1 + 0xB4)), 25.0f, 10.0f);
                        }
                        func_0018D7B0(arg0, 5);
                        func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.8f);
                        var_s0 = 1;
                    }
                    break;
                case 7:
                case 6:
                case 9:
                case 8:
                    x = *(float *)(arg1 + 0xB0);
                    z = *(float *)(arg1 + 0xB8);
                    d = (x - 129.7f) * (x - 129.7f) + (z - 150.5f) * (z - 150.5f);
                    if (d < 25.0f || (!(*(float *)(arg1 + 0xA8) <= 142.0f) && !(*(float *)(arg1 + 0xA4) <= 230.0f))) {
                        if (!(*(float *)(arg1 + 0xA4) <= 217.1f)) {
                            *(float *)(arg0 + 0x10) = 148.6f;
                            *(float *)(arg0 + 0x18) = 129.2f;
                            if (!(*(float *)(arg0 + 0x14) <= 282.4f)) {
                                *(float *)(arg0 + 0x14) = 282.4f;
                                D_008105D4 = 282.4f;
                            } else if (*(float *)(arg0 + 0x14) < 240.7f) {
                                *(float *)(arg0 + 0x14) = 240.7f;
                                D_008105D4 = 240.7f;
                            }
                        } else {
                            *(float *)(arg0 + 0x10) = 136.7f;
                            *(float *)(arg0 + 0x18) = 182.0f;
                            if (!(*(float *)(arg0 + 0x14) <= 223.6f)) {
                                *(float *)(arg0 + 0x14) = 223.6f;
                                D_008105D4 = 223.6f;
                            } else if (*(float *)(arg0 + 0x14) < 146.2f) {
                                *(float *)(arg0 + 0x14) = 146.2f;
                                D_008105D4 = 146.2f;
                            }
                        }
                        D_008105D0 = *(float *)(arg0 + 0x10);
                        D_008105D8 = *(float *)(arg0 + 0x18);
                        { int t = 10; float e = (float)t; func_00192010(arg0, *(float *)(arg0 + 0x8C) + (*(float *)(arg0 + 0x5C) + *(float *)(arg1 + 0xB4)), 25.0f, e); }
                        func_0018D7B0(arg0, 5);
                        func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.8f);
                        var_s0 = 1;
                    } else {
                        d = (x - 129.8f) * (x - 129.8f) + (z - 160.5f) * (z - 160.5f);
                        if (d < 25.0f) {
                            if (!(*(float *)(arg0 + 0x14) <= 223.6f)) {
                                *(float *)(arg0 + 0x14) = 223.6f;
                                D_008105D4 = 223.6f;
                            } else if (*(float *)(arg0 + 0x14) < 146.2f) {
                                *(float *)(arg0 + 0x14) = 146.2f;
                                D_008105D4 = 146.2f;
                            }
                            *(float *)(arg0 + 0x10) = 136.7f;
                            *(float *)(arg0 + 0x18) = 182.0f;
                            D_008105D0 = *(float *)(arg0 + 0x10);
                            D_008105D8 = *(float *)(arg0 + 0x18);
                            func_00192010(arg0, *(float *)(arg0 + 0x8C) + (*(float *)(arg0 + 0x5C) + *(float *)(arg1 + 0xB4)), 25.0f, 10.0f);
                            func_0018D7B0(arg0, 5);
                            func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.8f);
                            var_s0 = 1;
                        }
                    }
                    break;
                }
            }
            break;
        case 0xB:
            if (*(float *)(arg1 + 0xA4) < 185.0f && *(float *)(arg1 + 0xA8) < 220.0f) {
                if (!(*(float *)(arg1 + 0xA0) <= 359.0f) && *(float *)(arg1 + 0xA0) < 394.8f) {
                    func_0022FCA0(arg0, arg1);
                    *(float *)(arg0 + 0x18) = 219.0f;
                    *(float *)(arg0 + 0x14) = 220.0f;
                    func_0018D7B0(arg0, 5);
                    func_0018C6A0(arg0 + 0x10, &D_008105D0, 1.5f);
                    func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 1.0f);
                    var_s0 = 1;
                    break;
                }
            }
            switch (*(int *)(arg1 + 0x230)) {
            case 7:
            case 6:
            case 9:
            case 8:
                d = (*(float *)(arg1 + 0xA0) - 321.5f) * (*(float *)(arg1 + 0xA0) - 321.5f) + (*(float *)(arg1 + 0xA8) - 216.7f) * (*(float *)(arg1 + 0xA8) - 216.7f);
                if (d < 64.0f) {
                    *(float *)(arg0 + 0x10) = 366.6f;
                    *(float *)(arg0 + 0x18) = 216.1f;
                    func_00192010(arg0, *(float *)(arg0 + 0x8C) + (*(float *)(arg0 + 0x5C) + *(float *)(arg1 + 0xB4)), 25.0f, 20.0f);
                    func_0018D7B0(arg0, 5);
                    if (*(int *)(arg1 + 0x230) == 7) {
                        func_00102948(&D_008105D0, arg0 + 0x10);
                    } else {
                        func_0018C6A0(arg0 + 0x10, &D_008105D0, 0.8f);
                    }
                    func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.8f);
                    var_s0 = 1;
                }
                break;
            }
            break;
        case 0xD:
            if ((int)D_00810702 > 7) {
                if (func_823FE0() != 0) {
                    *(float *)(arg0 + 0x10) = 801.3f;
                    *(float *)(arg0 + 0x14) = 282.3f;
                    *(float *)(arg0 + 0x18) = 1171.0f;
                    func_0018D7B0(arg0, 5);
                    func_0018C6A0(arg0 + 0x10, &D_008105D0, 1.2f);
                    func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.7f);
                    var_s0 = 1;
                } else if (*(unsigned char *)(arg1 + 0xF) == 0xB) {
                    arg0[1] = 4;
                    var_s0 = 1;
                    arg0[2] = 0;
                } else if (func_00194D10(arg0, arg1, 0) != 0) {
                    *(float *)(arg0 + 0x10) = 839.8f;
                    *(float *)(arg0 + 0x14) = 198.0f;
                    *(float *)(arg0 + 0x18) = 1217.3f;
                    func_0018D7B0(arg0, 5);
                    func_0018C6A0(arg0 + 0x10, &D_008105D0, 0.7f);
                    func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.7f);
                    var_s0 = 1;
                } else if (*(float *)(arg1 + 0xA0) < 663.0f && *(float *)(arg1 + 0xA8) < 738.5f) {
                    *(float *)(arg0 + 0x10) = 650.9f;
                    *(float *)(arg0 + 0x14) = 187.6f;
                    *(float *)(arg0 + 0x18) = 785.3f;
                    func_0018D7B0(arg0, 5);
                    func_0018C6A0(arg0 + 0x10, &D_008105D0, 1.0f);
                    func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 1.0f);
                    var_s0 = 1;
                }
            }
            break;
        case 0xE:
            if (func_00230230(arg0, arg1) != 0) {
                var_s0 = 1;
            }
            break;
        case 0xF:
            if (D_00810701 == 1) {
                v = *(int *)(arg1 + 0x230);
                if (*(int *)(arg1 + 0x230) == 0x14 || *(int *)(arg1 + 0x230) == 0x15) {
                    *(float *)(arg0 + 0x94) = -10.0f - *(float *)(arg0 + 0xC);
                }
            }
            break;
        case 0x11:
            d = (340.0f - *(float *)(arg1 + 0xA0)) * (340.0f - *(float *)(arg1 + 0xA0)) + (270.0f - *(float *)(arg1 + 0xA8)) * (270.0f - *(float *)(arg1 + 0xA8));
            if (42025.0f > d && 19600.0f < d) {
                *(float *)(arg0 + 0x98) = 20.0f;
            }
            break;
        case 0x13:
            if (D_00810701 == 0) {
                if (func_001944B0(arg0, arg1, D_008106F2) != 0) {
                    var_s0 = 1;
                } else {
                    v = *(int *)(arg1 + 0x230);
                    if (*(int *)(arg1 + 0x230) == 0x14 || *(int *)(arg1 + 0x230) == 0x15) {
                        *(float *)(arg0 + 0x94) = -43.0f - *(float *)(arg0 + 0xC);
                    }
                }
            } else {
                if (func_001944B0(arg0, arg1, 7) != 0) {
                    var_s0 = 1;
                } else {
                    switch (*(int *)(arg1 + 0x230)) {
                    case 7:
                    case 6:
                    case 9:
                    case 8:
                        d = (*(float *)(arg1 + 0xA0) - 892.1f) * (*(float *)(arg1 + 0xA0) - 892.1f) + (*(float *)(arg1 + 0xA8) - 929.5f) * (*(float *)(arg1 + 0xA8) - 929.5f);
                        if (d < 64.0f) {
                            *(float *)(arg0 + 0x10) = 874.8f;
                            *(float *)(arg0 + 0x18) = 887.1f;
                            func_00192010(arg0, *(float *)(arg0 + 0x8C) + (*(float *)(arg0 + 0x5C) + *(float *)(arg1 + 0xB4)), 25.0f, 20.0f);
                            func_0018D7B0(arg0, 5);
                            func_0018C6A0(arg0 + 0x10, &D_008105D0, 0.8f);
                            func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.8f);
                            var_s0 = 1;
                        }
                        break;
                    }
                }
            }
            break;
        }
        if (var_s0 == 0) {
            func_001921D0(arg0, arg1, 0);
        }
        break;
    case 2:
        func_00193D90(arg0, arg1);
        func_0018D7B0(arg0, 0);
        break;
    case 3:
        func_001921D0(arg0, arg1, 1);
        break;
    case 4:
        func_001916C0(arg0, arg1, 0);
        sub = arg0[2];
        switch (sub) {
        case 0:
            *(short *)(arg0 + 8) = 0x78;
            arg0[2] = arg0[2] + 1;
            /* fallthrough */
        case 1:
            cnt = *(short *)(arg0 + 8) - 1;
            *(short *)(arg0 + 8) = cnt;
            if (cnt == 0) {
                arg0[2] = arg0[2] + 1;
            }
            *(float *)(arg0 + 0x10) = 669.3f;
            *(float *)(arg0 + 0x14) = 182.3f;
            *(float *)(arg0 + 0x18) = 1082.5f;
            func_0018C6A0(arg0 + 0x10, &D_008105D0, 1.1f);
            func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.6f);
            break;
        case 2:
            *(float *)(arg0 + 0x10) = 765.6f;
            *(float *)(arg0 + 0x14) = 279.1f;
            *(float *)(arg0 + 0x18) = 1103.4f;
            v = func_0018C6A0(arg0 + 0x10, &D_008105D0, 0.6f);
            v |= func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.48f);
            if (v == 7) {
                *(short *)(arg0 + 8) = 0x78;
                arg0[2] = arg0[2] + 1;
            }
            break;
        case 3:
            cnt = *(short *)(arg0 + 8) - 1;
            *(short *)(arg0 + 8) = cnt;
            if (cnt == 0) {
                arg0[2] = arg0[2] + 1;
                func_001AEDE0(4, 0);
            }
            /* fallthrough */
        case 4:
            *(float *)(arg0 + 0x10) = 773.6f;
            *(float *)(arg0 + 0x14) = 387.3f;
            *(float *)(arg0 + 0x18) = 1136.7f;
            func_0018C6A0(arg0 + 0x10, &D_008105D0, 0.6f);
            func_0018C4B0(&D_008105D0, *(float *)(arg0 + 0x14), 0.32f);
            break;
        }
        break;
    }
    func_00191210();
    func_00193EB0(arg0, arg1, var_s0);
}
