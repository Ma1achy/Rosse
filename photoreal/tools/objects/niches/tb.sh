#!/bin/bash
# Builds the tests and copies the program out, so that pictures being drawn meanwhile are not disturbed.   ./tb.sh [filter...]
cd "$(dirname "$0")"; mkdir -p out; T=$(CARGO_TARGET_DIR=out/tt cargo test --release --no-run 2>&1 | tee /dev/stderr | sed -n 's/.*(\(out.*\)).*/\1/p'); cp "$T" out/tests-bin; [ $# = 0 ] || ./out/tests-bin "$@" --nocapture --test-threads=1
