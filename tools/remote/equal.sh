#!/bin/bash
# The trace before its text was cut apart, beside the one of now.
set -u
npx playwright install --with-deps chromium-headless-shell > /dev/null 2>&1 || npx playwright install --with-deps chromium
git fetch --depth 1 origin "${BASE:-0b0813daa86d3b7bbe753f0b585e3fc574e85a9e}" && git worktree add ../old FETCH_HEAD && ln -s "$PWD/node_modules" ../old/node_modules
node tools/body/equal.mjs ../old "$@"
