#!/usr/bin/env bash
# Builds the geology core, draws flat maps of generated wet worlds as the engine makes them, and times the making. Throwaway: never joins.
set -euo pipefail
mkdir -p out; lscpu | grep -E "Model name|^CPU\(s\)" || true
d=src/land-makers/geology; ( cd $d/core && RUSTFLAGS="--remap-path-prefix $HOME=/build" cargo build --release --target wasm32-unknown-unknown )
cp $d/core/target/wasm32-unknown-unknown/release/geology.wasm $d/geology.wasm; v=$(sha256sum $d/geology.wasm | cut -c1-12); perl -pi -e "s/(geology\.wasm', import\.meta\.url\), ')[0-9a-f]{12}/\${1}$v/" $d/index.ts; grep -c "$v" $d/index.ts; cp $d/geology.wasm out/; echo "geology.wasm $v"
npx tsc --noEmit | head -40 || true
run() { node --import ./tools/remote/hook.mjs --experimental-transform-types --no-warnings "$@"; }
echo "== the six kept worlds, old file against new"; node tools/remote/same.mjs tools/remote/geology-before.wasm $d/geology.wasm
echo "== rain by distance from the sea"; run tools/remote/rain.mts
echo "== worlds"; run tools/remote/worlds.mts 1 2 3 4 5 6 7 8
pip install --quiet numpy pillow; python3 tools/remote/draw.py 1 2 3 4 5 6 7 8; ls -la out
