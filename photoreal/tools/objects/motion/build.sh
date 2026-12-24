#!/bin/sh
# Builds motion.wasm for motion.ts. Needs: rustup target add wasm32-unknown-unknown.
set -e; cd "$(dirname "$0")"; cargo build --release --lib --target wasm32-unknown-unknown; cp target/wasm32-unknown-unknown/release/rosse_motion.wasm motion.wasm; ls -l motion.wasm | awk '{print $5, "bytes"}'
