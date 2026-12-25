#!/bin/bash
# Tables and old numbers that the creatures still lack: sizes of the reptiles, the weight of the old sheet's fliers and its groups again, the bleached reef by its old program; then the tests that hold them.
set -x
OUT="$PWD/out"; H="$PWD"; mkdir -p "$OUT" /tmp/a /tmp/n; R="node --max-old-space-size=4000 tools/fauna/run.mjs"
( for i in 1 2 3 4 5 6 7 8 9; do timeout 1200 $R tools/fauna/reptiles.ts frog snake tripod-newt glass-sail streamer cistern tortoise turtle crocodile diplodocus || break; cp src/fauna/reptiles/sizes.json "$OUT/"; done ) > "$OUT/reptiles.txt" 2>&1 &
( export FLIER_KG=$($R tools/remote/mass.ts); echo "FLIER_KG $FLIER_KG"; for s in worlds-flier worlds-grazer mix-and-lend; do $R tools/fauna/groups.ts $s; done; cp src/fauna/cast/groups.ts src/fauna/cast/bred.ts "$OUT/" ) > "$OUT/groups.txt" 2>&1 &
( git fetch --depth 1 origin cloud/reef-life && git worktree add ../old FETCH_HEAD; L=../old/photoreal/tools/objects/reef-life; cp tools/remote/reef/told.ts tools/remote/reef/dump.ts $L/
  node --max-old-space-size=5000 tools/fauna/run.mjs tools/remote/reef/new.ts /tmp/n bleached
  (cd $L && node --experimental-strip-types --no-warnings --max-old-space-size=5000 dump.ts /tmp/a bleached && node --experimental-strip-types --no-warnings --max-old-space-size=5000 told.ts bleached | cut -c1-600; cp told.jsonl "$OUT/bleached.jsonl")
  python3 tools/remote/reef/compare.py /tmp/a /tmp/n bleached | tee "$OUT/compare-bleached.txt" ) > "$OUT/bleached.txt" 2>&1 &
wait; tail -n 60 "$OUT"/*.txt | cut -c1-400
npx vitest run tests/unit/kinds/bred-groups.test.ts tests/unit/kinds/all-sea.test.ts tests/unit/kinds/air-places.test.ts tests/unit/alien-sites.test.ts tests/unit/page-thread.test.ts --maxWorkers=4 --testTimeout=1200000 2>&1 | tail -150 | tee "$OUT/test.txt"
