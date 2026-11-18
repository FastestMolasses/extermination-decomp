// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 4
// AREA15 overlay, runtime 0x00825430 (splat/link name 008253F0; overlay code is
// linked 0x40 below where it runs), 0x8D4 bytes.
// Role (read from the instructions): driven by the player's position relative
//  to (869, 951.5): scratchpad 0x70003A20/24 hold the offsets; inside the |x|
//  < 7.7, -2 < z < 9.5 box it either pins the angle of the object at
//  *D_00275B40 (+0x74) to +-1.3788 (z < 0) or eases the amplitude +0x1F4
//  toward a target from z and x (limit 79 degrees, 0.01 blend, sound 0x404
//  above 30 degrees); outside it runs a free oscillation (+0x1FC phase +=
//  +0x200, sound 0x403 when the phase crosses zero in either direction and
//  when it wraps at +-pi, amplitude *0.985, stop below 0.02).
//  Then func_001C6380, func_001A2370(self, object + 0x90), +1 =
//  func_001B1630(+0xB0..B8) and func_001B1B70 when the angle is beyond
//  +-1.3613569. State 0 init (+0x200 = 0.08). States 2/3 func_001AFC10.
// Byte-identical and compiled (lane MATCH-7, 2026-11-17; was a NEARMISS at
//  96.42%). Levers, each read from the original's instructions:
//  - the scratchpad words 0x70003A20 / 24 / 2C / 3C are four separate
//    relocated extern arrays (one struct made the compiler reload the +4 word
//    after the +0xC read); the swing product is stored to 0x70003A24 and read
//    back in the compare, which is the register-to-itself float move;
//  - the clamped angle is stored through the literal address 0x70003A2C and
//    read back through the extern for the compare with +0x1F4, which is the
//    original's true reload of the word (a store and a load with the same
//    spelling are forwarded);
//  - the phase step is one condition expression (the +0x200 step read first
//    into b, the sum built in b and stored), so the store sinks into the
//    branch delay slot; using b there also gives b its early live range, on
//    which the later swing compare's register depends;
//  - the +0x1F4 compare reads the field through self, not through p1.
extern unsigned char **D_00275B40;
extern float D_00810350[];
extern float D_70003A20[];
extern float D_70003A24[];
extern float D_70003A2C[];
extern float D_70003A3C[];
extern int func_001B0FD0(unsigned char *self);
extern void func_001C6380(unsigned char *self);
extern float func_0011DF78(float x);
extern float func_0011E2A8(float x);
extern void func_001FBD50(unsigned char *self, int id, int a2, float f12);
extern void func_001A2370(unsigned char *self, void *p);
extern unsigned char func_001B1630(float x, float y, float z);
extern void func_001B1B70(unsigned char *self);
extern void func_001AFC10(unsigned char *self);

void func_overlay_AREA15_008253F0(unsigned char *self) {
    float a;
    float b;
    float *p1;
    float *p3;
    float *p5;
    switch (self[4]) {
    case 0:
        func_001B0FD0(self);
        func_001C6380(self);
        *(int *)(self + 0x1F0) = 0;
        *(float *)(self + 0x1FC) = 0.0f;
        *(float *)(self + 0x200) = 0.08f;
        *(float *)(self + 0x204) = 0.0f;
        break;
    case 1:
        D_70003A20[0] = D_00810350[0] - 869.0f;
        D_70003A24[0] = D_00810350[2] - 951.5f;
        if (func_0011DF78(D_70003A20[0]) < 7.7f && D_70003A24[0] > -2.0f && D_70003A24[0] < 9.5f) {
            if (D_70003A24[0] < 0.0f) {
                if (*(int *)(self + 0x1F0) > 0 && D_70003A20[0] > -2.0f) {
                    *(float *)(D_00275B40[0] + 0x74) = 1.3788102f;
                } else if (*(int *)(self + 0x1F0) < 0 && D_70003A20[0] < 2.0f) {
                    *(float *)(D_00275B40[0] + 0x74) = -1.3788102f;
                }
                *(float *)(self + 0x1FC) = 1.5707964f;
                *(float *)(self + 0x1F4) = *(float *)(D_00275B40[0] + 0x74);
            } else {
                if (*(int *)(self + 0x1F0) == 0) {
                    *(float *)(self + 0x1F4) = -*(float *)(self + 0x1F4);
                    if (D_00810350[9] > 0.0f) {
                        *(int *)(self + 0x1F0) = 1;
                    } else {
                        *(int *)(self + 0x1F0) = -1;
                    }
                }
                p5 = (float *)(self + 0x1F0) + 5;
                if (!*(float *)(self + 0x204) &&
                    func_0011DF78(*(float *)(D_00275B40[0] + 0x74)) > 0.5235988f) {
                    func_001FBD50(self, 0x404, 0, 300.0f);
                    *p5 = 1.0f;
                }
                p3 = (float *)(self + 0x1F0) + 3;
                if ((b = *(float *)(self + 0x200), b = *(float *)(self + 0x1FC) + b, *(float *)(self + 0x1FC) = b) > 3.1415927f) {
                    *p3 = -3.1415927f;
                } else if (b < -3.1415927f) {
                    *p3 = 3.1415927f;
                }
                if (*(int *)(self + 0x1F0) >= 0) {
                    D_70003A2C[0] = 4.0f + D_70003A20[0];
                    if (D_70003A2C[0] < 0.0f) {
                        D_70003A2C[0] = 0.0f;
                    }
                    D_70003A2C[0] = 2.0799727f * ((9.5f - D_70003A24[0]) * D_70003A2C[0]);
                    if (D_70003A2C[0] > 79.0f) {
                        D_70003A2C[0] = 79.0f;
                    }
                    if (D_70003A2C[0] < 0.0f) {
                        D_70003A2C[0] = 0.0f;
                    }
                    *(float *)0x70003A2C = (3.1415927f * D_70003A2C[0]) / 180.0f;
                    p1 = (float *)(self + 0x1F0) + 1;
                    if (D_70003A2C[0] < *(float *)(self + 0x1F4)) {
                        D_70003A24[0] = *p1 * func_0011E2A8(*p3);
                        b = D_70003A2C[0];
                        if (b < D_70003A24[0]) {
                            D_70003A2C[0] = D_70003A24[0];
                            *p1 = D_70003A24[0];
                        } else {
                            *p1 = *p1 - 0.01f * (*p1 - b);
                        }
                    } else {
                        *p1 = D_70003A2C[0];
                        *p3 = 1.5707964f;
                    }
                } else {
                    D_70003A2C[0] = D_70003A20[0] - 4.0f;
                    if (D_70003A2C[0] > 0.0f) {
                        D_70003A2C[0] = 0.0f;
                    }
                    D_70003A2C[0] = 2.0799727f * ((9.5f - D_70003A24[0]) * D_70003A2C[0]);
                    if (D_70003A2C[0] < -79.0f) {
                        D_70003A2C[0] = -79.0f;
                    }
                    if (D_70003A2C[0] > 0.0f) {
                        D_70003A2C[0] = 0.0f;
                    }
                    *(float *)0x70003A2C = (3.1415927f * D_70003A2C[0]) / 180.0f;
                    p1 = (float *)(self + 0x1F0) + 1;
                    if (D_70003A2C[0] > *(float *)(self + 0x1F4)) {
                        D_70003A24[0] = *p1 * func_0011E2A8(*p3);
                        b = D_70003A2C[0];
                        if (b > D_70003A24[0]) {
                            D_70003A2C[0] = D_70003A24[0];
                            *p1 = D_70003A24[0];
                        } else {
                            *p1 = *p1 + 0.01f * (b - *p1);
                        }
                    } else {
                        *p1 = D_70003A2C[0];
                        *p3 = 1.5707964f;
                    }
                }
                *(float *)(D_00275B40[0] + 0x74) = D_70003A2C[0];
            }
        } else {
            *(int *)(self + 0x1F0) = 0;
            p1 = (float *)(self + 0x1F0) + 1;
            if (func_0011DF78(*(float *)(self + 0x1F4)) > 0.02f) {
                D_70003A3C[0] = *(float *)(self + 0x1FC);
                p3 = (float *)(self + 0x1F0) + 3;
                *(float *)(self + 0x1FC) += *(float *)(self + 0x200);
                if (*(float *)(self + 0x1FC) < 0.0f && D_70003A3C[0] > 0.0f) {
                    func_001FBD50(self, 0x403, 0, 300.0f * *p1);
                }
                if (*p3 > 0.0f && D_70003A3C[0] < 0.0f) {
                    func_001FBD50(self, 0x403, 0, 300.0f * *p1);
                }
                if (*p3 > 3.1415927f) {
                    *p3 = -3.1415927f;
                    func_001FBD50(self, 0x403, 0, 300.0f * *p1);
                } else if (*p3 < -3.1415927f) {
                    *p3 = 3.1415927f;
                    func_001FBD50(self, 0x403, 0, 300.0f * *p1);
                }
                a = *p1 * func_0011E2A8(*p3);
                D_70003A24[0] = a;
                *(float *)(D_00275B40[0] + 0x74) = a;
                *p1 *= 0.985f;
            } else {
                *(float *)(D_00275B40[0] + 0x74) = 0.0f;
                *p1 = 0.0f;
                *(int *)(self + 0x1F0) = 0;
            }
            *(float *)(self + 0x204) = 0.0f;
        }
        func_001C6380(self);
        func_001A2370(self, D_00275B40[0] + 0x90);
        self[1] = func_001B1630(*(float *)(self + 0xB0), *(float *)(self + 0xB4),
                                *(float *)(self + 0xB8));
        if (self[1] != 0) {
            a = *(float *)(D_00275B40[0] + 0x74);
            if (a < -1.3613569f || a > 1.3613569f) {
                func_001B1B70(self);
            }
        }
        (*(void (**)(unsigned char *))(self + 0x4C))(self);
        break;
    case 2:
    case 3:
        func_001AFC10(self);
        break;
    }
}
