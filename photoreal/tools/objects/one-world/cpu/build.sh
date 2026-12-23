#!/bin/sh
# build.sh OUT: transpile the renderer's shaders and compile the CPU sky.
set -e; T=$(cd "$(dirname "$0")" && pwd); N=$(cd "$T/../../../nebula-shapes" && pwd)
R=hb_sample,hb_mean,hb_march,hb_fill,hb_shape,hb_mip,hb_store,hii_begin,hii_step,hii_limit,cpu_disc,cpu_smooth,vt_prims_march,vt_gauss_cdf,vt_load
python3 "$N/wgsl2cpp.py" "$T" sky.wgsl "$1.gen.hpp" $R
clang++ -std=c++20 -O3 -march=native -fno-math-errno -ffp-contract=fast -w -I"$N" "-DGEN=\"$1.gen.hpp\"" "$T/sky.cpp" -o "$1"
