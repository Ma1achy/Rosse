#!/bin/bash
# The walk through every sort of mist and the old laws: numbers of the old text, then the new text held to them.
set -u
mkdir -p out; M=src/shaders/photometric/body/mist.wgsl; cp $M /tmp/new.wgsl
cp tools/remote/old-mist.txt $M; echo "=== OLD TEXT WRITES"; MIST_WALK=write npx vitest run tests/unit/mist-walk.test.ts 2>&1 | tail -30; cp tests/unit/mist-walk.json out/
cp /tmp/new.wgsl $M; git diff --stat; echo "=== NEW TEXT IS HELD TO IT"; npx vitest run tests/unit/mist-walk.test.ts tests/unit/effects.test.ts tests/unit/falls.test.ts tests/unit/site-cloud.test.ts tests/unit/engine/mist.test.ts 2>&1 | tail -60; exit ${PIPESTATUS[0]}
