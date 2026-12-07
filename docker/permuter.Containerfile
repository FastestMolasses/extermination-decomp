# The image the build, the gate and the matching tools run in (`exterm-permuter`).
# It is `exterm-toolchain` (docker/Dockerfile) plus:
#   - the i386 C library, which the 32-bit ee-gcc 2.9 binaries need;
#   - the decomp-permuter dependencies (python3-toml, python3-levenshtein,
#     python3-pycparser, cpp, gcc);
#   - a mips-linux-gnu-objdump name for the mipsel objdump, which the permuter calls.
#
# Build exterm-toolchain first, then:
#   container build -t exterm-permuter -f docker/permuter.Containerfile docker
FROM exterm-toolchain:latest
ENV DEBIAN_FRONTEND=noninteractive
RUN dpkg --add-architecture i386 \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
      python3-toml python3-levenshtein python3-pycparser cpp gcc \
      libc6:i386 \
 && ln -sf /usr/bin/mipsel-linux-gnu-objdump /usr/local/bin/mips-linux-gnu-objdump \
 && rm -rf /var/lib/apt/lists/*
