// func_001CABA0: byte-matched (objdiff 100%), readable C (lane MATCH-6, 2026-11-17; was a NEARMISS at 94.04).
// Wave 2026-10-27 fixed the handle/node saved-register swap (twin func_001CACC0's
// `if (handle >= 0) { ... }` shape and its single-expression packet-header stores).
// Lever (lane MATCH-6, two small batches): mwcc hoisted the gp-relative D_00275B44 load above
// the arg1 test. Two volatile accesses that must stay in order stop it: the pointer global is
// declared `char * volatile` AND the radius is read `*(volatile float *)(arg1 + 0x20)`. Either
// one alone does nothing (a volatile load is only ordered against other volatile accesses, so
// the load can still move up as long as it crosses none).
//
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 4

//
// Spawns/refreshes a UI or effect node. Computes a float param f = (arg1 ?
// *(float*)(arg1+0x20) : 20.0f) and calls handle = func_001CA7B0(D_00275B44+0xB0, f);
// bails if handle < 0. Caches node = *(D_00275670+0x1C), then func_001D8C20(1) and
// func_001C7420(arg0, 0x3F5, 3). Dispatches on handle: if handle!=0 pick
// func_001D3D90 (odd) or func_001D3990 (even); if handle==0 call func_001D3990 --
// all with arg1. Then writes a fixed DMA/packet header into *(D_00275670+0x1C):
// byte+3 = 0x60, word+4 = 0, half+0 = 0, advances the pointer by 0x10, calls
// func_001D8C20(0), and finishes with func_001CAAC0(D_00275B44+0xB0, node).

extern int func_001CA7B0(char *p, float x);
extern int func_001D8C20(int a0);
extern void func_001C7420(char *a0, int a1, int a2);
extern void func_001D3D90(char *a0);
extern void func_001D3990(char *a0);
extern int func_001CAAC0(char *a0, char *a1);

extern char * volatile D_00275B44;
extern char *D_00275670;

void func_001CABA0(char *arg0, char *arg1)
{
    float f;
    int handle;
    char *node;
    char *base;

    if (arg1 != 0) {
        f = *(volatile float *)(arg1 + 0x20);
    } else {
        f = 20.0f;
    }
    handle = func_001CA7B0(D_00275B44 + 0xB0, f);
    if (handle >= 0) {
        node = *(char **)(D_00275670 + 0x1C);
        func_001D8C20(1);
        func_001C7420(arg0, 0x3F5, 3);
        if (handle != 0) {
            if (handle & 1) {
                func_001D3D90(arg1);
            } else {
                func_001D3990(arg1);
            }
        } else {
            func_001D3990(arg1);
        }
        base = D_00275670;
        *(char *)(*(char **)(base + 0x1C) + 3) = 0x60;
        *(int *)(*(char **)(base + 0x1C) + 4) = 0;
        *(short *)(*(char **)(base + 0x1C) + 0) = 0;
        *(char **)(base + 0x1C) = *(char **)(base + 0x1C) + 0x10;
        func_001D8C20(0);
        func_001CAAC0(D_00275B44 + 0xB0, node);
    }
}
