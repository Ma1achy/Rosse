#!/bin/bash
# The purple sea by its old program on this machine: whether a last digit of the arithmetic moves the same bodies as in the engine.
set -x
OUT="$PWD/out"; H="$PWD"; mkdir -p "$OUT" /tmp/o
git fetch --depth 1 origin cloud/ocean-world && git worktree add ../old FETCH_HEAD && cd ../old && git apply "$H/tools/remote/ocean.patch" || exit 1
cd photoreal/tools/objects/planet-ocean && cargo build --release 2>&1 | tail -3 || exit 1
B=$(ls target/release/planet-ocean ../target/release/planet-ocean 2>/dev/null | head -1)
timeout 3000 "$B" alien purple --count --k 1 --ss 1 --steps 40 --fine 0.5 --out /tmp/o 2>/tmp/o/err | grep -E "^BODY|^TELL" > /tmp/o/purple.txt; tail -c 300 /tmp/o/err; grep -c BODY /tmp/o/purple.txt; grep TELL /tmp/o/purple.txt | cut -c1-400
gzip -9 < /tmp/o/purple.txt > "$OUT/purple.txt.gz"
