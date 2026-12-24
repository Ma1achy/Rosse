#!/bin/sh
# near.sh KIND BONE SIDE [key=value ...]: a finished animal from 3 m, out/near-KIND.png. SIDE: direction the lens stands in, degrees from the animal's own ahead (negative: its right)
cd "$(dirname "$0")"; k=$1; b=$2; s=$3; shift 3; off=$(python3 -c "import math;a=math.radians($s);print(f'{2.95*math.cos(a):.3f},{2.95*math.sin(a):.3f},{${UP:-.25}}')")
printf "camera aim=a,$b off=$off shift=${SHIFT:-0,0,0} fov=${FOV:-50} size=1600,1000\nview sun ${SUN:-300 24}\nview spp 24\nview cloud .3\nview shaded 1\nanimal a kind=$k seed=${SEED:-3} ${GO:-rest=1} fine=${FINE:-.7}\n" > "out/near-$k.cast"; ./shot.sh "out/near-$k.cast" "near-$k" "$@" | tail -1
