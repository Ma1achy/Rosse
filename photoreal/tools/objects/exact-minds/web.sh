#!/bin/sh
# Native fingerprints against those of WebAssembly. Needs: rustup target add wasm32-unknown-unknown.
set -e; cd "$(dirname "$0")"; mkdir -p out
cargo build --release --lib --target wasm32-unknown-unknown; cargo run --release --example print > out/native.txt
node web.mjs target/wasm32-unknown-unknown/release/rosse_exact_minds.wasm out/native.txt
