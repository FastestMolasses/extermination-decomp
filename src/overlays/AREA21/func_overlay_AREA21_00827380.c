// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 4
// AREA21 overlay, runtime 0x008273C0 (splat/link name 00827380; overlay code
//  is linked 0x40 below where it runs), 0x280 bytes.
// Role: sub 0 placements [49], [50]. As 0x827640 (offsets 0.3 / 0.2 /
//  0.4) plus func_001FC3C0(self, +0x1F8, 0x450, 150.0, 4096.0) and the
//  *(D_00275B40 + 4) object's +0x78 turning by -0.523 a frame.
// Byte-identical and compiled (lane MATCH-7, 2026-11-17; was a NEARMISS at
//  96.50%). Levers: both float arguments of the func_001FC3C0 call are int
//  locals converted into float locals (`int t = 150; int u = 4096; float e =
//  (float)t; float g = (float)u;`, MATCH-6's int-staged constant), which sets
//  150.0 up first; and the block pointer is written in the argument list
//  ((int *)(self + 0x1F0) + 2) with no function-scope local, which builds it
//  last. Either one alone left the pointer first. The jump table is placed
//  by tools/overlay/jt_pin.py at the link.
typedef void (*ActorFn)(unsigned char *);
#define F(o) (*(float *)(self + (o)))
#define REC(o) (*(unsigned char **)(D_00275B40 + (o)))
extern char *D_00275B40;
extern int func_001B0FD0(unsigned char *self);
extern void func_001C6380(unsigned char *self);
extern void func_001FC3C0(unsigned char *self, void *blk, int id, float f12, float f13);
extern float func_001B1470(float a);
extern void func_001AFC10(unsigned char *self);

void func_overlay_AREA21_00827380(unsigned char *self) {
    switch (self[4]) {
    case 0:
        func_001B0FD0(self);
        func_001C6380(self);
        F(0x1F0) = F(0xB0);
        F(0x1F4) = F(0xB4);
        *(int *)(self + 0x1F8) = -1;
        break;
    case 1:
        *(short *)(self + 0x28) += 1;
        switch (*(short *)(self + 0x28) & 7) {
        case 0:
            F(0xB0) = F(0x1F0);
            F(0xB4) = F(0x1F4);
            break;
        case 1:
            F(0xB0) = F(0x1F0) - 0.3f;
            F(0xB4) = F(0x1F4);
            break;
        case 2:
            F(0xB0) = F(0x1F0);
            F(0xB4) = F(0x1F4) - 0.2f;
            break;
        case 3:
            F(0xB0) = F(0x1F0);
            F(0xB4) = 0.2f + F(0x1F4);
            break;
        case 4:
            F(0xB0) = 0.3f + F(0x1F0);
            F(0xB4) = F(0x1F4);
            break;
        case 5:
            F(0xB0) = F(0x1F0) - 0.2f;
            F(0xB4) = 0.4f + F(0x1F4);
            break;
        case 6:
            F(0xB0) = 0.3f + F(0x1F0);
            F(0xB4) = F(0x1F4) - 0.2f;
            break;
        case 7:
            F(0xB0) = 0.2f + F(0x1F0);
            F(0xB4) = 0.2f + F(0x1F4);
            break;
        }
        {
            int t = 150;
            int u = 4096;
            float e = (float)t;
            float g = (float)u;
            func_001FC3C0(self, (int *)(self + 0x1F0) + 2, 0x450, e, g);
        }
        *(float *)(REC(4) + 0x78) = func_001B1470(*(float *)(REC(4) + 0x78) - 0.523f);
        func_001C6380(self);
        (*(ActorFn *)(self + 0x4C))(self);
        break;
    case 2:
    case 3:
        func_001AFC10(self);
        break;
    }
}
