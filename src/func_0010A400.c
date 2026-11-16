// func_0010A400: byte-matched (objdiff 100%), readable C.
// COMPILER: eegcc
// EEGCC_AS: 2.96
// (2.96 gas: matching wave 2026-10-27 sweep; it fills call/return delay slots as the original does)
// CFLAGS: -O2

extern unsigned char D_00276080;

int func_0010A400(int src, int count) {
    long *tag = (long *)((((int)&D_00276080) & 0x0FFFFFFF) | 0x20000000);
    int r = 0x105;
    while (count > 0) {
        int chunk = (0xFFF40 < count) ? 0xFFF40 : count;
        int id;
        int qwc;
        int lo;
        count -= chunk;
        lo = src & 0x0FFFFFFF;
        id = count ? 3 : 0;
        qwc = (chunk + 15) / 16;
        *tag = ((long)lo << 32) |
               ((long)id << 28) |
               (long)(unsigned int)qwc;
        src += chunk;
        tag = (long *)((char *)tag + 0x10);
    }
    *(volatile int *)0x1000B430 = ((int)&D_00276080) & 0x0FFFFFFF;
    *(volatile int *)0x1000B420 = 0;
    *(volatile int *)0x1000B400 = r;
    return r;
}
