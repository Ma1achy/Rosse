#!/bin/bash
# Which world, family and weight put the names of the old sheet of fliers where they stand; the best last.
mkdir -p out; L=""; for m in 0 14; do for w in lyre vesper terra w1 w2 w3 w4 w5 w6 w7 w8 w9 w10 w11 w12; do for f in 0 1 2; do L="$L $w,$f,$m"; done; done; done
echo $L | tr ' ' '\n' | xargs -P 4 -n 6 node --max-old-space-size=3000 tools/fauna/run.mjs tools/remote/fliers.ts 2>&1 | tee out/fliers.txt | cut -c1-200
echo BEST; sort -n out/fliers.txt | grep , | head -12
