#!/bin/bash
# The debugging tools, tried in software: a small picture with planted faults, then one ground of the engine at low sun, its dust left out. For one run, never to join.
set -u
npx playwright install --with-deps chromium-headless-shell > /dev/null 2>&1 || npx playwright install --with-deps chromium > /dev/null 2>&1
mkdir -p out; RED=""; W=/tmp/look; mkdir -p $W; export SOFT=1 SOFTWARE=1
node_modules/.bin/vitest run tests/unit/look.test.ts tests/unit/soft-browser.test.ts 2>&1 | tail -30; [ "${PIPESTATUS[0]}" = 0 ] || RED="$RED tests"
timeout 900 node tools/debug/self-test.mjs $W 2>&1 || RED="$RED self-test"
if [ "${ENGINE:-1}" = 1 ]; then
  sed -e 's/"width": 640, "height": 400/"width": 480, "height": 300, "settle": 0, "png": false/' -e 's/"look": {/"look": { "readback": "scene",/' tools/debug/jobs/ground-low-sun.json > $W/jobs.json
  timeout 5000 node tools/body/capture.mjs $W/engine $W/jobs.json 2>&1 | cut -c1-1500; D=$W/engine/ground-look; L="node tools/debug/look.mjs"
  if [ -f $D/frame.json ]; then for c in frame graph check holes; do echo "== $c"; $L $c $D > out/$c.txt 2>&1; head -c 7000 out/$c.txt; done
    $L dump $D '^layer light$|linear picture$' --png out/pic --most 12; $L holes $D '^layer light$' | tee out/holes-light.txt | head -40
    P=$(awk '/follow/{print $NF; exit}' out/holes-light.txt); echo "PLACE $P"; [ -n "$P" ] && $L follow $D $P
    A=${P:-240.5,200.5}; X=${A%%.*}; Y=${A##*,}; Y=${Y%%.*}
    timeout 900 node tools/debug/run.mjs $D body_trace 2>&1 | tail -12
    timeout 900 node tools/debug/run.mjs $D body_trace --at $X,$Y --rows 250 > out/one.txt 2>&1; head -c 9000 out/one.txt
    timeout 900 node tools/debug/run.mjs $D body_trace --at $X,$Y --cpu 1 --rows 250 > out/cpu.txt 2>&1; head -c 3000 out/cpu.txt
    timeout 900 node tools/debug/run.mjs $D body_trace --bad number > out/bad.txt 2>&1; head -c 4000 out/bad.txt
    tar cJf out/take.txz -C $W/engine ground-look 2>/dev/null; ls -la out; [ "$(stat -c %s out/take.txz)" -lt 90000000 ] || rm out/take.txz
  else RED="$RED engine"; fi
fi
[ -z "$RED" ] && echo "ALL GREEN" || { echo "RED:$RED"; exit 1; }
