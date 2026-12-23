#!/bin/sh
# build.sh: transpile the renderer's march shader to C++ and compile the ray evaluator. Needs python3 and clang++.
set -e; cd "$(dirname "$0")"; mkdir -p build
python3 wgsl2cpp.py ../../../src/shaders/photometric dust-volume-march.wgsl build/march.gen.hpp ks_classify,ks_tail,ks_light,ks_dense1,ks_denseN,ks_prim,light_froxel gamer_noise,vt_gas_direct_with_heights,stellar_emissivity,ks_interval,dv_froxel
python3 - <<'P'
import re
s=open('build/march.gen.hpp').read()
# rays anywhere on the screen, any phase, any footprint: the jitter and the footprint become inputs
i=s.index('static float3 dv_jitter(',s.index('static float3 dv_jitter(')+1); j=s.index('{',i); d=0
for k in range(j,len(s)):
    d+=(s[k]=='{')-(s[k]=='}')
    if d==0: break
s=s[:j]+'{ return RJ[(g.y&1)*16+(g.x&15)]; }'+s[k+1:]
s=s.replace('namespace w{\n','namespace w{\nstatic float3 RJ[32];static float FPX=2.f;static float*FROX;static int FRW,FRH;\n',1)
s,n=re.subn(r'(\bpix = )2\.0f / focal',r'\1FPX / focal',s); assert n>=1,n
s,m=re.subn(r'textureStore\(out_froxel, g, (.*?)\);\n',r'{float4 q=\1;for(int c=0;c<4;c++)FROX[4*((size_t)(g.z*FRH+g.y)*FRW+g.x)+c]=q[c];}\n',s); assert m==1
s,m=re.subn(r'DV_MAX_STEPS = 1024u','DV_MAX_STEPS = 1048576u',s); assert m==1   # the truth takes more steps than the shader's cap
open('build/march.gen.hpp','w').write(s); print('footprints patched',n)
P
${CXX:-clang++} -std=c++20 -O3 -march=native -fno-math-errno -ffp-contract=fast -w '-DGEN="build/march.gen.hpp"' rays.cpp -o ${OUT:-build/rays}
