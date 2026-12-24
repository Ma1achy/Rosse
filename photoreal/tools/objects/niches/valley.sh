#!/bin/bash
# The valley's six spots, one after another.   ./valley.sh OUT [key=value ...]   VIEWS: name x,y,eye,az,el,fov,sunaz,sunel (m, degrees from east)
cd "$(dirname "$0")"; O=$1; shift; mkdir -p $O; export SITE=peak
while read -r n v; do [ -n "$ONLY" ] && [[ " $ONLY " != *" $n "* ]] && continue; [ -f out/$n.bin ] || VIEW=$v THREADS=4 ./target/release/niches land valley out/$n > out/$n.txt 2>&1; node dress.ts out/$n $O/$n.png "$@" > $O/$n.log 2>&1; tail -1 $O/$n.log; done <<'V'
v1-wood -3802,-1618,1.7,110,3,64,215,46
v2-shaded -3556,-2684,1.8,178,3,64,215,46
v3-lime -1762,-370,1.8,14,0,62,215,42
v4-line -2438,-640,4,236,-9,62,130,40
v5-snowbed 3100,1046,1.8,130,-5,62,215,42
v6-flush 3062,1892,1.8,62,-4,62,215,42
V
