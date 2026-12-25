#!/usr/bin/env bash
# Flat maps of generated wet worlds as the engine makes them. Throwaway: never joins.
set -euo pipefail
mkdir -p out; run() { node --import ./tools/remote/hook.mjs --experimental-transform-types --no-warnings "$@"; }
run tools/remote/worlds.mts 1 2 3 4 5 6 7 8
pip install --quiet numpy pillow; python3 tools/remote/draw.py 1 2 3 4 5 6 7 8; rm -f out/*.f32; ls -la out
