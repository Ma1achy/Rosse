#!/bin/sh
# round.sh LIST "render keys" : draws the named shots of shots.txt (all if LIST is -) into out/NAME.png
cd "$(dirname "$0")"; grep -v '^#' shots.txt | while IFS='|' read -r n s k d; do case " $1 " in " - "|*" $n "*) ;; *) continue;; esac; ./target/release/builders $s out/$n.f32 calm=2 hold=1.1 $k $2 </dev/null 2>/dev/null; python3 develop.py out/$n.f32 out/$n.png $d </dev/null | cut -c1-120; done
