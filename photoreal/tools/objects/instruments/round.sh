#!/bin/sh
# round.sh LIST "render keys": draws the named shots of shots.txt (- for all) into out/NAME.png
cd "$(dirname "$0")"; mkdir -p out; grep -v '^#' shots.txt | while IFS='|' read -r n s k d; do case " $1 " in " - "|*" $n "*) ;; *) continue;; esac; ${BIN:-./target/release/instruments} $s out/$n.f32 calm=2 hold=0.8 bounces=3 $k $2 </dev/null 2>/dev/null; python3 ../space-builders/develop.py out/$n.f32 out/$n.png $d </dev/null | cut -c1-120; done
