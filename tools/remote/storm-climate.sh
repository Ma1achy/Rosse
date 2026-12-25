#!/bin/bash
# The climate of day 38 over the second old land, whose hour 33 the storm over the sea stands in: its exact state before the last two days, as src/weather/core.ts packs it.
set -e; mkdir -p out; node_modules/.bin/vitest run --maxWorkers=1 --minWorkers=1 --testTimeout=6900000 tests/unit/zz-storm-climate.test.ts 2>&1 | tail -30; ls -l out; sha256sum out/*
