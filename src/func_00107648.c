// func_00107648: byte-matched (objdiff 100%), readable C.
// COMPILER: eegcc
// CFLAGS: -O2

typedef struct {
    char pad0[0xA0];
    int fA0;
    int fA4;
    char padA8[0x40];
    int fE8;
} Ctx;

typedef struct {
    char pad0[0x40];
    Ctx *ctx;
} Top;

typedef struct {
    char pad0[0x18];
    long long f18;
    long long f20;
    int f28;
    int f2C;
    int f30;
    int f34;
    int f38;
    int f3C;
    int f40;
    int f44[3];
    int f50[3];
    int f5C;
    int f60;
} Rec;

extern Top *D_002412F4;

extern Rec *D_00241300;
extern Rec *D_00241304;
extern Rec *D_00241308;
extern Rec *D_0024130C;
extern Rec *D_00241310;
extern Rec *D_00241314;
extern Rec *D_00241318;
extern Rec *D_0024131C;
extern Rec *D_00241320;

extern int D_00241448;
extern int D_00241470;
extern int D_00241474;
extern int D_0024147C;
extern int D_002414AC;
extern int D_002414B0;
extern int D_002414C0;
extern int D_002414C8;
extern int D_002414E8[];
extern int D_002414F8[];
extern int D_00241530;
extern int D_00241534;
extern Rec *D_00241544;
extern Rec *D_00241548;
extern Rec *D_0024154C;
extern long long D_00241B88;
extern long long D_00241B90;

int func_00107648(int flip)
{
    Ctx *ctx;
    Rec *dst = 0;
    Rec *tmp;
    Rec *sel;
    int need;
    int ret;

    need = (D_002414AC == 3) ? 2 : 4;
    ctx = D_002412F4->ctx;
    ret = 0;

    if (D_0024147C == 3) {
        D_00241544 = D_00241308;
        D_00241548 = D_00241314;
        D_0024154C = D_00241320;

        if (ctx->fA0 + ctx->fA4 >= need) {
            ctx->fE8 = 0;
            D_00241534 = 0;
            D_00241530 = 0;
        }

        if (ctx->fE8 != 0 || D_00241534 != 0) {
            if (D_00241530 == 0) {
                D_00241300->f28 = 0;
                D_0024130C->f28 = 0;
                D_00241318->f28 = 0;
            }
        }
        ctx->fE8 = 0;
        D_00241534 = 0;

        if (D_002414AC == 3) {
            if ((D_00241300->f28 == 1 || D_00241530 != 0) && D_00241304->f28 == 1)
                ret = 1;
        } else {
            if ((D_0024130C->f28 == 1 && D_00241318->f28 == 1) ||
                D_00241530 != 0) {
                if (D_00241310->f28 == 1 && D_0024131C->f28 == 1)
                    ret = 1;
            }
        }
    } else {
        if (flip == 0) {
            tmp = D_00241300;
            D_00241300 = D_00241304;
            D_00241304 = tmp;
            tmp = D_0024130C;
            D_0024130C = D_00241310;
            D_00241310 = tmp;
            tmp = D_00241318;
            D_00241318 = D_0024131C;
            D_0024131C = tmp;
        }

        D_00241544 = D_00241304;
        D_00241548 = D_00241310;
        D_0024154C = D_0024131C;

        if (D_002414AC == 3) {
            if (D_0024147C != 2 || D_00241300->f28 == 1)
                ret = 1;
        } else {
            sel = (D_002414AC == 1) ? D_0024131C : D_00241310;
            if (D_0024147C != 2 || (flip != 0 && sel->f28 == 1) ||
                (D_0024130C->f28 == 1 && D_00241318->f28 == 1))
                ret = 1;
        }
    }

    switch (D_002414AC) {
    case 3:
        dst = D_00241544;
        break;
    case 1:
        dst = D_00241548;
        break;
    case 2:
        dst = D_0024154C;
        break;
    }

    dst->f2C = D_0024147C;
    dst->f30 = D_002414AC;
    dst->f34 = D_00241448;
    dst->f38 = D_002414C8;
    dst->f3C = D_002414B0;
    dst->f40 = D_002414C0;
    dst->f18 = D_00241B88;
    dst->f20 = D_00241B90;
    dst->f28 = 0;
    dst->f44[0] = D_002414E8[0];
    dst->f44[1] = D_002414E8[1];
    dst->f44[2] = D_002414E8[2];
    dst->f50[0] = D_002414F8[0];
    dst->f50[1] = D_002414F8[1];
    dst->f50[2] = D_002414F8[2];
    dst->f5C = D_00241470;
    dst->f60 = D_00241474;

    return ret;
}
