#!/usr/bin/env bash
# Builds the core of the march inside a giant, checks types and its test, and draws one old view from the shader's text on the processor.
set -euo pipefail; root=$(pwd); mkdir -p out work/sites; nproc; clang++ --version | head -1; pip install --quiet numpy
(cd src/deep/core && CARGO_TARGET_DIR="$root/work/target" RUSTFLAGS="--remap-path-prefix $HOME=/build" cargo build --release --target wasm32-unknown-unknown)
cp work/target/wasm32-unknown-unknown/release/deep.wasm src/deep/deep.wasm; v=$(sha256sum src/deep/deep.wasm | cut -c1-12); sed -i -E "s/(deep.wasm', import.meta.url\), ')[0-9a-f]{12}/\1$v/" src/deep/core.ts; echo "version $v"; cp src/deep/deep.wasm out/
npx tsc --noEmit -p . || echo TYPES RED
npx vitest run --maxWorkers=4 tests/unit/giants/deep.test.ts tests/unit/wasm-paths.test.ts tests/unit/body-budget.test.ts || echo TESTS RED
python3 tools/planetary/deep-proof.py work
npx esbuild tools/planetary/deep-proof.ts --bundle --platform=node --format=esm --loader:.wgsl=text --outfile=work/proof.mjs --log-level=error; cp src/deep/deep.wasm work/; cp src/deep/sites/wake.site work/sites/
W=${WIDE:-960}; H=$((W * 9 / 16))
timeout 100m node --max-old-space-size=9000 work/proof.mjs work work/run "$W" "$H" '{"sun":[7,75],"at":[60,-110,45],"yaw":10,"pitch":-12,"fov":65}' || echo PROOF RED
python3 - "$W" "$H" <<'P'
import glob, numpy as np, sys
w, h = map(int, sys.argv[1:]); a = sum(np.fromfile(f, '<f4').reshape(2, h, w, 4) for f in sorted(glob.glob('work/light?')))
np.savez_compressed('out/tops.npz', light=a[0].astype('f2'), through=a[1].astype('f2')); print('mean light', a[0][..., :3].mean((0, 1)), 'through', a[1].mean((0, 1)))
P
ls -la out
