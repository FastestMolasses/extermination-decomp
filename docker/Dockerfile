# Toolchain container for the Extermination matching decompilation (base image,
# `exterm-toolchain`). The image the build and the gate use is `exterm-permuter`
# (the Containerfile in the local, untracked decomp-permuter checkout
# tools/permuter/: this image plus the i386 C library ee-gcc needs and the
# decomp-permuter dependencies).
#
# The period-correct compiler is Metrowerks CodeWarrior `mwccmips.exe`
# (2.3.1.01) — a *32-bit* Windows PE. It runs on Linux under `wibo`, a minimal
# Win32 syscall shim. The proprietary mwcc/mwld binaries are NOT baked in — the
# user supplies them under tools/mwccps2*/ and they are bind-mounted at run time.
#
# IMPORTANT — Apple Silicon: this image is arm64 (native, no Rosetta). The
# CodeWarrior PE is 32-bit x86, and Rosetta 2 translates only 64-bit x86 — it
# cannot run 32-bit x86 code (it faults with "invalid gdt selector"). The
# prebuilt wibo releases are 64-bit programs that run a 32-bit PE through a CPU
# mode switch, which neither Rosetta nor `qemu-x86_64` user mode can emulate, so
# no wibo is baked into this image: docker/build-wibo.sh builds a genuine 32-bit
# wibo (tools/bin/wibo32, git-ignored) and the compiler runs under QEMU
# user-mode emulation as `qemu-i386 tools/bin/wibo32 <compiler>.exe`.
# The MIPS assembler is arm64-native cross-binutils, so only the compiler
# itself pays the emulation cost.
#
# Built/run with Apple's `container` CLI (see CLAUDE.md / docs/PROGRESS.md):
#   container build -t exterm-toolchain -f docker/Dockerfile docker
#   docker/build-wibo.sh                      # once: tools/bin/wibo32
#   container run --rm -v "$PWD:/work" -w /work exterm-toolchain \
#       qemu-i386 tools/bin/wibo32 tools/mwccps2/mwccmips.exe ...
FROM debian:13-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      python3 \
      binutils-mips-linux-gnu binutils-mipsel-linux-gnu \
      qemu-user \
      wget ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# No wibo here: the prebuilt 64-bit release this file used to download to
# /usr/bin/wibo cannot run the 32-bit compiler under qemu (see above) and nothing
# used it. The 32-bit one comes from docker/build-wibo.sh.

WORKDIR /work
