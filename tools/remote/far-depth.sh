#!/bin/bash
# Seconds, tiles and galaxies of the catalogue against depth, on one core each. Three views at once, so that no two share a core.
set -e
npx esbuild tools/remote/far-depth.ts --bundle --platform=node --format=esm --outfile=/tmp/far.mjs
run() { N=$1 DEG=$2 MAGS=$3 timeout 100m node --max-old-space-size=4000 /tmp/far.mjs || true; }
run field 0.03 20,22,24,26,28 & run telescope 0.4 16,17,18,19,20 & run wide 30 10,11,12,13 &
wait
run camera 6 13,14,15,16
