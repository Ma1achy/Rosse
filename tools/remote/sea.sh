#!/bin/bash
# What lives in the ten places of the all-sea world that are not yet held to their old program (cloud/ocean-world): it says so itself, by a patch that only prints.
set -x
OUT="$PWD/out"; H="$PWD"; mkdir -p "$OUT" /tmp/o
git fetch --depth 1 origin cloud/ocean-world && git worktree add ../old FETCH_HEAD && cd ../old && git log -1 --format=%H && git apply "$H/tools/remote/ocean.patch" || exit 1
cd photoreal/tools/objects/planet-ocean && cargo build --release 2>&1 | tail -3 || exit 1
B=$(ls target/release/planet-ocean ../target/release/planet-ocean 2>/dev/null | head -1)
for n in dusk eaves keel keel-night alone calm dawn break fall roof rains; do
  timeout 1500 "$B" porter $n --k 1 --ss 1 --out /tmp/o > /tmp/o/$n.txt 2> /tmp/o/$n.err; echo "$n ended $?"; tail -c 300 /tmp/o/$n.err; grep TELL /tmp/o/$n.txt | tee -a "$OUT/tell.tsv" | cut -c1-500
  grep -E "BODY|MESH|TELL" /tmp/o/$n.txt | gzip -9 > "$OUT/$n.txt.gz"
done
cd "$H"; npx vitest run tests/unit/kinds/all-sea.test.ts --testTimeout=1200000 2>&1 | tail -60 | tee "$OUT/test.txt"; du -sh "$OUT"
