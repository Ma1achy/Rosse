#!/bin/bash
# The trace before its text was cut apart, beside the one of now: the same sources but for the shaders and the pass, whose old texts lie in old-shaders.tgz.
set -u
mkdir -p out
git worktree add ../old HEAD > /dev/null 2>&1 && ln -s "$PWD/node_modules" ../old/node_modules && tar xzf tools/remote/old-shaders.tgz -C ../old
M=src/shaders/photometric/body/mist.wgsl; cp $M /tmp/new.wgsl; cp ../old/$M $M
MIST_WALK=write npx vitest run tests/unit/mist-walk.test.ts 2>&1 | tail -40; cp tests/unit/mist-walk.json out/; cat tests/unit/mist-walk.json
cp /tmp/new.wgsl $M; npx vitest run tests/unit/mist-walk.test.ts 2>&1 | tail -40
npx playwright install --with-deps chromium-headless-shell > /dev/null 2>&1 || npx playwright install --with-deps chromium
free -g; SOFT=1 MIST=plain node tools/body/equal.mjs ../old
