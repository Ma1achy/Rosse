#!/bin/bash
# The trace before its text was cut apart, beside the one of now: the same sources but for the shaders, whose old texts lie in old-shaders.tgz.
set -u
npx playwright install --with-deps chromium-headless-shell > /dev/null 2>&1 || npx playwright install --with-deps chromium
git worktree add ../old HEAD > /dev/null 2>&1 && ln -s "$PWD/node_modules" ../old/node_modules && tar xzf tools/remote/old-shaders.tgz -C ../old
diff -rq src ../old/src
node tools/body/equal.mjs ../old
