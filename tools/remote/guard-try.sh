#!/bin/bash
# Tries the guarded way of tools/body/equal.mjs once, on one small scene in software, before a graphics card gets it. What it shows is whether the script runs.
set -u
git worktree add ../old HEAD > /dev/null 2>&1 && ln -s "$PWD/node_modules" ../old/node_modules && tar xzf tools/remote/old-shaders.tgz -C ../old
npx playwright install --with-deps chromium-headless-shell > /dev/null 2>&1 || npx playwright install --with-deps chromium
export GPU_STOP_FILE=/tmp/gpu-stop SOFT=1 GUARD=1 MIST=plain
timeout 1500 node tools/body/equal.mjs ../old "two suns, globe"; echo "exit $?"; ls /tmp/gpu-stop* 2>/dev/null; cat /tmp/gpu-stop-probes 2>/dev/null | cut -c1-400
