#!/bin/bash
# Bakes the means of both noises (tools/gamer-lut.ts) and says whether what was there before is the same.
set -e
D=src/photometric/physics/data; mkdir -p out; cp $D/gamer-mean.json out/before.json; cp $D/gamer-lut.r16f out/lut-before.r16f
time npx vite-node tools/gamer-lut.ts
cp $D/gamer-mean.json out/gamer-mean.json
cmp $D/gamer-lut.r16f out/lut-before.r16f && echo "filter table: the same bytes" || echo "filter table: other bytes"
node -e "
const f=require('fs'),a=JSON.parse(f.readFileSync('out/before.json')),b=JSON.parse(f.readFileSync('out/gamer-mean.json'));let w=0;
a.mean.forEach((r,i)=>r.forEach((x,j)=>w=Math.max(w,Math.abs(b.mean[i][j]/x-1))));
console.log('means of the first noise: greatest relative difference',w,'keys same',JSON.stringify(a.of)===JSON.stringify(b.of));
console.log('second noise',JSON.stringify(b.lanes.of),b.lanes.mean.map(r=>r.length+': '+Math.min(...r)+' to '+Math.max(...r)));"
rm out/before.json out/lut-before.r16f
