#!/bin/sh
# Copies of the sibling branches' code, only to be tested: other/metrics, other/compact-objects (ignored by git).
cd "$(dirname "$0")" && mkdir -p other && top=$(git rev-parse --show-toplevel)
for b in metrics compact-objects; do git -C "$top" archive "origin/cloud/$b" "photoreal/tools/objects/$b" | tar x -C "$(pwd)/other" --strip-components=3; done
