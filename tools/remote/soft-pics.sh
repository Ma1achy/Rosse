#!/usr/bin/env bash
# Engine pictures drawn on the processor (SwiftShader), one process a picture, and how long each took. Throwaway: never joins.
# JOBS="creature nod wet-globe" chooses; LIMIT is minutes a picture.
set -uo pipefail
mkdir -p out; lscpu | grep -E "Model name|^CPU\(s\)" || true; free -g | head -2 || true
npx playwright install --with-deps chromium-headless-shell > install.log 2>&1 || { tail -20 install.log; exit 1; }
for job in ${JOBS:-creature nod wet-globe wet-globe-whole}; do
  echo "== $job"; began=$SECONDS
  SOFTWARE=1 timeout -k 20 "${LIMIT:-24}m" node tools/remote/soft-pics.mjs out tools/remote/soft-pics.json "$job" 2>&1 | cut -c1-1500 | tee "out/$job.txt"
  echo "$job: exit ${PIPESTATUS[0]}, $((SECONDS - began)) s in all"
done
rm -rf out/vite-*; ls -la out
for job in ${JOBS:-creature nod wet-globe wet-globe-whole}; do [ -f "out/$job.png" ] || exit 1; done
