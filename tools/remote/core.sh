#!/usr/bin/env bash
# Holes in open sea floor by the old and the new geology core, the six kept worlds, and the young coast on the old program's squares. Throwaway: never joins.
set -euo pipefail
mkdir -p out; run() { node --max-old-space-size=6000 --import ./tools/remote/hook.mjs --experimental-transform-types --no-warnings "$@"; }
run tools/remote/coast.mts home-young & a=$!
echo "== the core before"; run tools/remote/deep.mts
cp tools/remote/core/geology.wasm tools/remote/core/index.ts src/land-makers/geology/; echo "== the core after"; run tools/remote/deep.mts
node tools/remote/same.mjs tools/remote/geology-before.wasm src/land-makers/geology/geology.wasm
wait $a; pip install --quiet numpy pillow; python3 tools/remote/coast.py; rm -f out/*.f32; ls -la out
