#!/bin/bash
# The columns of an X-ray pulsar, and a feeding star from near, beside the study's own programs.
set -uo pipefail
root=$PWD; mkdir -p out/pairs; pip install -q numpy scipy numba pillow || exit 1
git fetch -q --depth 1 origin cloud/compact-look-4 && git worktree add -q ../old4 FETCH_HEAD || exit 1
objects=photoreal/tools/objects; command -v clang++ >/dev/null || { sudo apt-get -q update && sudo apt-get -q install -y clang; }
bad=0; part() { echo "=== $1"; shift; "$@" 2>&1 | grep -v -i warn | grep -v '^  x\|^{' | tail -40; [ ${PIPESTATUS[0]} = 0 ] || { echo FAILED; bad=1; }; }
# One ray through the middle of each pixel and every step at its middle, in both.
sed -i -E 's/rnd\(ix, iy, sp, [^)]*\)/.5f/g' ../old4/$objects/compact-look/feed2.cpp ../old4/$objects/compact-look/star2.cpp
cd ../old4/$objects/compact-look
export W=480 SPP=2; old=$root/out/pairs/old; pairs="dwarf-nova-star-near dwarf-nova-star dwarf-nova-quiet"
part "study's pairs" python3 $root/tools/remote/dump_pair.py $old $pairs
part "study's fed neutron star" python3 $root/tools/remote/dump_fed.py $old
cd $root; draw=tools/stars/compact/draw-pair.py
part "ours" python3 $draw out/pairs/new 480 $pairs x-ray-pulsar x-ray-pulsar-column --even --old $old
STUDY=warm part "with the study's heat" python3 $draw out/pairs/warm 480 $pairs --even --old $old
STUDY=both part "with the study's heat, relief and spots" python3 $draw out/pairs/both 480 $pairs --even --old $old
part "sheet" python3 tools/remote/sheet.py out/fed.png $old out/pairs/new $pairs x-ray-pulsar x-ray-pulsar-column
part "sheet, the study's skin" python3 tools/remote/sheet.py out/skin.png $old out/pairs/both $pairs
rm -rf out/pairs; ls -la out; exit $bad
