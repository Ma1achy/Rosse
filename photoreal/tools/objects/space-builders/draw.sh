#!/bin/sh
# draw.sh "names or -" "extra render keys" [dir]: draws shots of stations.txt into out/ (or dir), one after the other
cd "$(dirname "$0")"; D=${3:-out}; mkdir -p $D; grep -v '^#' stations.txt | while IFS='|' read -r n s k d; do case " $1 " in " - "|*" $n "*) ;; *) continue;; esac; ./target/release/builders $s $D/$n.f32 calm=2 hold=1.1 top=70 $k $2 </dev/null 2>$D/$n.log || { echo "$n failed"; continue; }; python3 develop.py $D/$n.f32 $D/$n.png $d </dev/null | cut -c1-110; done
