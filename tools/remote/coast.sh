#!/usr/bin/env bash
# Draws the home coast from the page maker's heights and colours. Throwaway: never joins.
set -euo pipefail
mkdir -p out; run() { node --max-old-space-size=6000 --import ./tools/remote/hook.mjs --experimental-transform-types --no-warnings "$@"; }
run tools/remote/coast.mts home & a=$!; run tools/remote/coast.mts home-young & b=$!; wait $a; wait $b
pip install --quiet numpy pillow; python3 tools/remote/coast.py home home-young; rm -f out/*.f32; ls -la out
