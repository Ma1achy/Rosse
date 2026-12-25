#!/usr/bin/env bash
# Looks for the places of the five views from high above and writes them into src/ground/kept.json; then the same test asks after all places.
set -uo pipefail
mkdir -p out
ALIEN_SITES=1 npx vitest run --maxWorkers=1 --minWorkers=1 --testTimeout=7200000 tests/unit/alien-sites.test.ts -t writes 2>&1 | tail -20
git diff --stat
git diff -U0 src/ground/kept.json | grep '^[-+]' | cut -c1-300
cp src/ground/kept.json out/kept.json
npx vitest run --maxWorkers=2 tests/unit/alien-sites.test.ts 2>&1 | tail -40
