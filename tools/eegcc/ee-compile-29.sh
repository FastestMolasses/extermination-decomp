#!/bin/bash
# UNUSED AND STALE (kept as history; nothing in the repo calls it). The build,
# the integrators and the permuter wrappers all use tools/eegcc/ee-compile.sh.
# This is an early copy of that wrapper; its old header said it "runs ee-gcc
# 2.96", but it runs the same ee-gcc 2.9-991111-01 cc1 + as as ee-compile.sh.
# Differences from ee-compile.sh (do not use this one for matching):
#   - the assembler is called WITHOUT -G0, so a float constant is loaded from a
#     gp-relative literal pool instead of being built in a register (the target
#     builds it): float-constant functions cannot match;
#   - it predefines __GNUC_MINOR__=96 / __GNUC_PATCHLEVEL__=0 (wrong for 2.9) and
#     the extra _mips, __ee__ and bare __mips macros that ee-compile.sh dropped;
#   - no EE_AS=2.96 switch (the per-file `// EEGCC_AS: 2.96` alternative assembler).
# ee-compile-29.sh <input.c> <output.o> [opt flags e.g. -O2]  — ee-gcc 2.9-991111-01 cc1+as via qemu-i386
set -e
IN="$1"; OUT="$2"; shift 2 || true; EXTRA="$*"; [ -z "$EXTRA" ] && EXTRA="-O2"
export QEMU_LD_PREFIX=/
P=tools/eegcc/ee-gcc2.9-991111-01
CC1="$P/lib/gcc-lib/ee/2.9-ee-991111-01/cc1"
AS="$P/ee/bin/as"
TS="${OUT%.o}.s"
qemu-i386 "$CC1" -lang-c -D__GNUC__=2 -D__GNUC_MINOR__=96 -D__GNUC_PATCHLEVEL__=0 \
  -Dmips -DMIPSEL -DR5900 -D_mips -D_MIPSEL -D_R5900 -D__ee__ -D__mips__ -D__MIPSEL__ -D__R5900__ \
  -D_MIPSEL -D_R5900 -D__mips -D__MIPSEL -D__R5900 -D__LANGUAGE_C -D_LANGUAGE_C -DLANGUAGE_C \
  "-D__SIZE_TYPE__=unsigned int" "-D__PTRDIFF_TYPE__=int" -D__LONG_MAX__=9223372036854775807L \
  -D__mips=3 -D__mips64 -D__mips_eabi -D__mips_single_float \
  "$IN" -G0 -quiet $EXTRA -o "$TS"
qemu-i386 "$AS" -EL -mabi=eabi -o "$OUT" "$TS"
rm -f "$TS"
