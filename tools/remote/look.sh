#!/bin/bash
# The debugging tools, tried in software: first on a small picture with planted faults, then on one ground of the engine at low sun. For one run, never to join.
set -u
npx playwright install --with-deps chromium-headless-shell > /dev/null 2>&1 || npx playwright install --with-deps chromium > /dev/null 2>&1
mkdir -p out; RED=""
npx tsc --noEmit -p . > out/types.txt 2>&1 || { head -20 out/types.txt; RED="$RED types"; }
node_modules/.bin/vitest run tests/unit/look.test.ts tests/unit/soft-browser.test.ts 2>&1 | tail -40; [ "${PIPESTATUS[0]}" = 0 ] || RED="$RED tests"
W=/tmp/look; mkdir -p $W; export SOFT=1 SOFTWARE=1
timeout 900 node tools/debug/self-test.mjs $W 2>&1 || RED="$RED self-test"
if [ "${ENGINE:-1}" = 1 ]; then
  cat > $W/jobs.json <<'J'
[{"id":"ground","pose":"ground","width":320,"height":200,"settle":0,"png":false,"look":{"readback":"scene","check":true,"pack":["body_trace","trace/"],"packs":4,"most":900}}]
J
  timeout 5000 node tools/body/capture.mjs $W/engine $W/jobs.json 2>&1 | cut -c1-1500; D=$W/engine/ground-look
  if [ -f $D/frame.json ]; then for c in frame graph check holes; do echo "== $c"; node tools/debug/look.mjs $c $D > out/$c.txt 2>&1; head -c 9000 out/$c.txt; done
    node tools/debug/look.mjs dump $D 'layer_light|canvas|scene' --png out/pic --most 6 | head -40; du -sh $D; else RED="$RED engine"; fi
fi
[ -z "$RED" ] && echo "ALL GREEN" || { echo "RED:$RED"; exit 1; }
