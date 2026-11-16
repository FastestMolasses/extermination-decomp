// Byte-matched (objdiff 100%), Fable wave 2. Levers: func_001D8690 is a `// TU_STATIC:` callee
// (same-TU register knowledge), and its fourth argument (flag) is declared so the caller's
// call site matches.
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 8
// TU_STATIC: func_001D8690

//
// Per-mode dispatch on the global mode word at D_00275670+0x246C. Modes
// 1/3/4/5/6 tail into func_001D8C30(mode). The default mode publishes the
// active record pointer D_00275688 = &D_00817BC0, then builds the transform:
// the func_001D8130/func_001D8340 stage uses arg0+0xB0 when the sub-id byte at
// arg0+0x98 is 0xFF, otherwise the pointer at arg0+0x110+sub*4 (+0xC0); that
// pointer is also passed as func_001D8340's 5th argument. The 0x20 flag bit of
// arg0+2 selects a path inside those helpers. Then func_001D8690 runs with the
// 0x20 bit, and -- when bit 0x40 of arg0+2 is set -- 64*velocity from arg0+0x80..
// is accumulated into arg2+0x30.. with the last component clamped
// (max(arg0[0x8C]-1, 0)).
//

extern void func_001D8130(int flag, int p);
extern void func_001D8340(char *arg0, int arg1, int arg2, int arg3, char *arg4);
static void func_001D8690(char *arg0, char *arg1, char *arg2, int flag);
#include "src/func_001D8690.c"
extern void func_001D8C30(int mode);
extern char *D_00275670;
extern char *D_00275688;
extern char D_00817BC0[];

void func_001D89D0(char *arg0, int arg1, char *arg2, int arg3) {
    int mode;
    unsigned char sub;
    int m;
    float c;

    mode = *(int *)(D_00275670 + 0x246C);
    if (mode == 1) {
        func_001D8C30(1);
        return;
    }
    if (mode == 3) {
        func_001D8C30(3);
        return;
    }
    if (mode == 4) {
        func_001D8C30(4);
        return;
    }
    if (mode == 5) {
        func_001D8C30(5);
        return;
    }
    if (mode == 6) {
        func_001D8C30(6);
        return;
    }

    D_00275688 = D_00817BC0;
    sub = *(unsigned char *)(arg0 + 0x98);
    if (sub == 0xFF) {
        func_001D8130(*(unsigned char *)(arg0 + 2) & 0x20, (int)(arg0 + 0xB0));
        func_001D8340(arg0, arg1, (int)arg2, *(unsigned char *)(arg0 + 2) & 0x20, arg0 + 0xB0);
    } else {
        m = *(int *)(((sub & 0xFF) << 2) + (int)arg0 + 0x110);
        func_001D8130(*(unsigned char *)(arg0 + 2) & 0x20, m + 0xC0);
        func_001D8340(arg0, arg1, (int)arg2, *(unsigned char *)(arg0 + 2) & 0x20, (char *)(m + 0xC0));
    }
    func_001D8690((char *)arg1, arg2, (char *)arg3, *(unsigned char *)(arg0 + 2) & 0x20);
    if (*(unsigned char *)(arg0 + 2) & 0x40) {
        *(float *)(arg2 + 0x30) += 64.0f * *(float *)(arg0 + 0x80);
        *(float *)(arg2 + 0x34) += 64.0f * *(float *)(arg0 + 0x84);
        *(float *)(arg2 + 0x38) += 64.0f * *(float *)(arg0 + 0x88);
        c = *(float *)(arg0 + 0x8C) - 1.0f;
        c = (c > 0.0f) ? c : 0.0f;
        *(float *)(arg2 + 0x3C) += 64.0f * c;
    }
}
