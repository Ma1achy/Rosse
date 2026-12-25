#!/bin/bash
# The columns of an X-ray pulsar, and a feeding star from near, beside the study's own programs.
set -uo pipefail
root=$PWD; mkdir -p out/pairs; pip install -q numpy scipy numba pillow || exit 1
git fetch -q --depth 1 origin cloud/compact-look-4 && git worktree add -q ../old4 FETCH_HEAD || exit 1
objects=photoreal/tools/objects; command -v clang++ >/dev/null || { sudo apt-get -q update && sudo apt-get -q install -y clang; }
# One ray through the middle of each pixel and every step at its middle, in both.
sed -i -E 's/rnd\(ix, iy, sp, [^)]*\)/.5f/g' ../old4/$objects/compact-look/feed2.cpp ../old4/$objects/compact-look/star2.cpp
cd ../old4/$objects/compact-look
W=480 SPP=2 python3 $root/tools/remote/dump_pair.py $root/out/pairs/old dwarf-nova-star-near dwarf-nova-star 2>&1 | grep -v -i warn | grep -v "^  x\|^{" | tail -20
W=480 SPP=2 python3 $root/tools/remote/dump_fed.py $root/out/pairs/old 2>&1 | grep -v -i warn | grep -v "^  x" | tail -20
cd $root
python3 tools/stars/compact/draw-pair.py out/pairs/new 480 dwarf-nova-star-near dwarf-nova-star x-ray-pulsar x-ray-pulsar-column --even --old out/pairs/old 2>&1 | grep -v '^{' | tail -30
python3 tools/remote/sheet.py out/fed.png out/pairs/old out/pairs/new dwarf-nova-star-near dwarf-nova-star x-ray-pulsar x-ray-pulsar-column
rm -rf out/pairs; ls -la out
