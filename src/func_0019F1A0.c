// func_0019F1A0: byte-matched (objdiff 100%), readable C.
// COMPILER: mwcc233
// CFLAGS: -O4,p -sdatathreshold 0
// SPAD: 0x70003208 0x7000320C 0x700031FC

typedef struct { short v[32]; } Node;
typedef struct { float f[3]; } Vec3;
extern int D_70003210[6];
extern short D_70003240[6];

extern Node *D_70003208;
extern int D_7000320C;
extern Vec3 *D_700031FC;

void func_0019F1A0(float *pt, unsigned int mask) {
    int i;

    for (i = 0; i < 6; i++) {
        if (mask & 1) {
            int base = D_70003210[i];
            int ax = i >> 1;
            float key = pt[ax];
            int lo = base;
            int mid = base + ((D_7000320C >> 1) << 1);
            int hi = base + (D_7000320C << 1);
            while (lo < mid) {
                if (D_700031FC[D_70003208[*(short *)mid].v[i]].f[ax] < key) {
                    lo = mid;
                } else {
                    hi = mid;
                }
                mid = lo + (((hi - lo) >> 1) & ~1);
            }
            if (!(D_700031FC[D_70003208[*(short *)lo].v[i]].f[ax] <= key)) {
                D_70003240[i] = 0;
            } else {
                D_70003240[i] = (lo - D_70003210[i]) >> 1;
            }
        }
        mask >>= 1;
    }
}
