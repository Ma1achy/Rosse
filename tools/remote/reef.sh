#!/bin/bash
# The living reefs against their old program (cloud/reef-life), thing by thing; then again with lengths taken there as roots, as the engine takes them.
set -x
OUT="$PWD/out"; mkdir -p "$OUT/tables" /tmp/a /tmp/b /tmp/n
V="kelp-forest,seagrass-bank,seagrass-bank 2,garden-10m,garden-2m,reef-wall,garden-20cm,fish-school,fish-school 2,vent-colony,drifters"
git fetch --depth 1 origin cloud/reef-life && git worktree add ../old FETCH_HEAD && git -C ../old log -1 --format=%H
node --max-old-space-size=6000 tools/fauna/run.mjs tools/remote/reef/new.ts /tmp/n "$V"
L=../old/photoreal/tools/objects; H="$PWD"
cp tools/remote/reef/told.ts tools/remote/reef/dump.ts $L/reef-life/
one() { for v in "${N[@]}"; do (cd $L/reef-life && timeout 1500 node --experimental-strip-types --no-warnings --max-old-space-size=6000 dump.ts "$1" "$v"); done; python3 "$H/tools/remote/reef/compare.py" "$1" /tmp/n "$V" | tee "$OUT/compare-$2.txt"; }
IFS=, read -ra N <<< "$V"
one /tmp/a as-it-was
(cd $L/reef-life && node --experimental-strip-types --no-warnings --max-old-space-size=6000 told.ts "vent-colony,drifters" | cut -c1-600; cp told.jsonl "$OUT/deep.jsonl")
npx vitest run tests/unit/kinds/reefs.test.ts 2>&1 | tail -60 | tee "$OUT/test.txt"
rm -rf $L/reef-life/out/cache
sed -i 's/=> Math.hypot(a\[0\], a\[1\], a\[2\]);/=> Math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);/' $L/planet-surfaces/core.ts; grep -n "const len" $L/planet-surfaces/core.ts
one /tmp/b with-roots
