#!/bin/sh
# Builds land/ground.wasm for land/core.ts. Needs: rustup target add wasm32-unknown-unknown. No wasm-opt --fast-math, no relaxed SIMD.
set -e; cd "$(dirname "$0")"; cargo build --release --lib --target wasm32-unknown-unknown
cp target/wasm32-unknown-unknown/release/rosse_exact_ground.wasm ../../../src/photometric/body/land/ground.wasm; wc -c ../../../src/photometric/body/land/ground.wasm
