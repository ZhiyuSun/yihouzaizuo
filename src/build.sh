#!/bin/bash
# compiles the renderer (build/film) and the caption pass (build/comp)
# ISPC=path/to/ispc if it is not on PATH; TARGET=avx2-i32x8 for a CPU without AVX-512
set -e; cd "$(dirname "$0")"; ISPC=${ISPC:-ispc}; TARGET=${TARGET:-avx512skx-x16}; O=../build/obj; mkdir -p $O
[ "$(cat $O/target 2>/dev/null)" = "$TARGET" ] || { rm -f $O/*; echo "$TARGET" > $O/target; }
[ -f ui_ids.h ] || python3 ui.py
for f in *.ispc; do b=${f%.ispc}; $ISPC --target=$TARGET -O3 --opt=fast-math --pic --woff $f -o $O/$b.o -h ${b}_ispc.h; done
ls *.cpp | xargs -P"$(nproc)" -I{} sh -c 'g++ -O3 -march=native -ffast-math -std=c++17 -c {} -o '$O'/{}.oo'
g++ -o ../build/film $O/*.oo $O/*.o; g++ -O3 -march=native -std=c++17 -x c++ comp.cc -o ../build/comp; echo "built build/film build/comp"
