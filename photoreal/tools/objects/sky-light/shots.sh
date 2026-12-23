#!/bin/sh
# pictures: sh shots.sh pic|truth|small "names or empty for all". pic: full size, light bent by the air, star's disc. truth, small: the pair that is compared, both with straight light
B=${B:-./target/release/sky-light}; W=${W:-1920}; H=${H:-1080}; S=${S:-4}; mkdir -p out/final
grep -v '^#' shots.txt | while IFS='|' read n p o c t; do n=$(echo $n); p=$(echo $p); t=$(echo $t); case " $2 " in "  "|*" $n "*) ;; *) continue;; esac; day=$(echo $o | sed 's/dark=1//')
  case $1 in pic) $B pic $p out/final/$n.lin w=$W h=$H spp=$S bend=1 disc=1 near=3 $day; python3 camera.py out/final/$n.lin out/final/$n.png $c;;
    small) $B pic $p out/final/$n.ours.lin w=480 h=270 spp=4 $o;;
    truth) if [ $p = flash ]; then $B flash $p out/final/$n.truth.lin w=480 h=270 n=${t}000; else $B truth $p out/final/$n.truth.lin w=480 h=270 spp=$t $o; fi;;
    sheet) python3 pair.py out/final/$n.truth.lin out/final/$n.ours.lin out/final/$n-check.png "$n" $c;; esac 2>&1 | grep -v block; done
