// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 0
// AREA11 overlay, runtime 0x00828050 (splat/link name 00828010; overlay code is
// linked 0x40 below where it runs), 0x120 bytes.
// Role: script callback (self, st) that moves +0xB4 and the player together.
// st +4 0: +0x2EC = 0,
// sound 0x452 and +0x2E8 = 0.26666668 when D_0081083A is set, else sound
// 0x453 and +0x2E8 = -0.26666668; st +4 += 1, returns 0. st +4 1: adds
// +0x2E8 to +0xB4, the player's y (D_00810354) and D_008105E4, calls
// func_001C6380 and counts +0x2EC; returns 1 at 150 frames, else 0. Other
// values return 1.
// Byte-identical and compiled (lane MATCH-7, 2026-11-17; was a NEARMISS at
//  94.17%). Levers:
//  - case 1 returns 0 below 150 frames and otherwise leaves the switch
//    (`if (n < 150) { return 0; } break;`), sharing the function's final
//    `return 1`; that gives the default case its own 1 in the branch delay
//    slot and the frame test its set-less-than branch;
//  - the two globals are `extern volatile float` and are read into two
//    block locals before either is written (g declared before f): the
//    original loads D_008105E4 before it stores D_00810354, with D_00810354
//    in the highest register and each sum in the +0x2E8 operand's register.
extern unsigned char D_0081083A;
extern volatile float D_00810354;
extern volatile float D_008105E4;
extern void func_001FBD50(unsigned char *self, int id, int a2, float f12);
extern void func_001C6380(unsigned char *self);

int func_overlay_AREA11_00828010(unsigned char *self, unsigned char *st) {
    switch (st[4]) {
    case 0:
        *(int *)(self + 0x2EC) = 0;
        if (D_0081083A != 0) {
            func_001FBD50(self, 0x452, 0, 300.0f);
            *(float *)(self + 0x2E8) = 0.266666681f;
        } else {
            func_001FBD50(self, 0x453, 0, 300.0f);
            *(float *)(self + 0x2E8) = -0.266666681f;
        }
        st[4]++;
        return 0;
    case 1:
        *(float *)(self + 0xB4) += *(float *)(self + 0x2E8);
        {
            float g;
            float f;
            f = D_00810354;
            g = D_008105E4;
            D_00810354 = f + *(float *)(self + 0x2E8);
            D_008105E4 = g + *(float *)(self + 0x2E8);
        }
        func_001C6380(self);
        (*(int *)(self + 0x2EC))++;
        if (*(int *)(self + 0x2EC) < 150) {
            return 0;
        }
        break;
    }
    return 1;
}
