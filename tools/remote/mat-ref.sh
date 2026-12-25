#!/bin/bash
# Numbers of the first pass's dark growth over its star (branch cloud/star-life), for the tests of the port. Results in out/.
set -euo pipefail
here=$PWD; mkdir -p out
git fetch --no-tags --depth 1 origin cloud/star-life
git worktree add --detach ../old FETCH_HEAD
python3 -m venv ../env && ../env/bin/pip -q install numpy pillow
export LIFE_OUT=$here/out/tmp; mkdir -p "$LIFE_OUT"
cd ../old/photoreal/tools/objects/star-life
"$here/../env/bin/python" "$here/tools/remote/mat_ref.py" "$here/out"
rm -rf "$LIFE_OUT"; ls -la "$here/out"
