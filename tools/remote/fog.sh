#!/usr/bin/env bash
# Bakes the level top of the valley fog. Throwaway: never joins.
set -euo pipefail
mkdir -p out
node --max-old-space-size=6000 --import ./tools/remote/hook.mjs --experimental-transform-types --no-warnings tools/land/valley-fog.mts out/valley-fog.json
ls -la out
