#!/bin/sh
# six.sh [key=value ...]: every finished kind alone on a bare floor, out/six.png
cd "$(dirname "$0")"
one() { n=$1; printf 'camera aim=a,trunk3 off=%s shift=%s fov=%s size=1100,700\nview sun %s\nview spp 10\nview cloud .1\nview shaded 1\nanimal a kind=%s go=%s seed=3\n%s\n' "$2" "$3" "$4" "${SUN:-300 26}" "$n" "$5" "$6" > out/$n.cast; ./shot.sh out/$n.cast $n fine=1.3 | grep -E "kg|panick"; }
one tyrannosaurus 5,-15,-.4 .2,0,-.7 42 1.28,2.2 "bend a neck* 3 0 0" & one brachiosaurus 10,-31,-2 .8,0,2.2 42 1.0,2.2 & wait
one triceratops 4.5,-10.5,.4 .5,0,-.4 42 .9,2.2 & one edmontosaurus 5,-12,.4 -.2,0,-.5 42 1.1,2.2 & wait
one stegosaurus 3.2,-7.4,.3 -.5,0,-.1 42 .8,2.2 & one borealopelta 3,-7,1 -.4,0,-.3 42 .8,2.2 & wait
python3 tile.py out/six.png 950 2 out/tyrannosaurus.png out/brachiosaurus.png out/triceratops.png out/edmontosaurus.png out/stegosaurus.png out/borealopelta.png
