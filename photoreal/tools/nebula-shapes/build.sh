#!/bin/sh
# build.sh OUT [checkout's photoreal dir]: transpile that checkout's shaders and compile.
set -e; T=$(cd "$(dirname "$0")" && pwd); P=${2:-$T/../..}; P=$(cd "$P" && pwd)
sed "s#\.\./\.\./src#$P/src#" "$T/cpu.wgsl" > "$1.wgsl"
R=hb_sample,hb_mean,hb_march,hb_fill,hb_shape,hb_mip,hb_store,hii_begin,hii_step,cpu_disc,cpu_young,vt_gauss_cdf,vt_load,hii_limit
python3 "$T/wgsl2cpp.py" / "$1.wgsl" "$1.gen.hpp" $R
grep -q "hii_limit(" "$1.gen.hpp" && F=-DHAS_LIMIT || F=
clang++ -std=c++20 -O3 -march=native -fno-math-errno -ffp-contract=fast -w -I"$T" $F "-DGEN=\"$1.gen.hpp\"" "$T/render.cpp" -o "$1"
