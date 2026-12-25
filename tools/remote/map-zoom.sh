#!/usr/bin/env bash
set -u
mkdir -p out/zoom
npx tsc --noEmit -p . | grep -v 'shoot2' | head -40
npx vitest run tests/unit/interface/map.test.ts tests/unit/interface/journey.test.ts tests/unit/interface/engine.test.ts tests/unit/interface/edit.test.ts tests/unit/interface/measure.test.ts tests/unit/interface/add.test.ts tests/unit/interface/visitor.test.ts tests/unit/systems/hole.test.ts tests/unit/systems/engine.test.ts 2>&1 | grep -E '✓|×|→|Tests |Error|❯'
SHOT_OUT="$PWD/out/zoom" npx vitest run tests/unit/interface/shoot2.test.ts --disableConsoleIntercept 2>&1 | grep -v '^$' | tail -50
