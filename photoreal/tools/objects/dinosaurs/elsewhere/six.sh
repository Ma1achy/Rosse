#!/bin/sh
# elsewhere/six.sh: the six imagined ones alone on a bare floor, under their own pull, out/elsewhere.png
cd "$(dirname "$0")/.."
one() { n=$1; printf 'camera aim=a,%s off=%s shift=%s fov=%s size=1100,700\nview sun 302 26\nview spp 10\nview cloud .15\nview shaded 1\nanimal a kind=%s go=%s seed=3\n' "$2" "$3" "$4" "$5" "$n" "$6" > out/$n.cast; ./shot.sh out/$n.cast $n fine=1.3 g=${7:-5.6} | grep -E "kg|panick"; }
one spanneck neck2 8,-28,3 1.2,0,-1.9 42 1.0,2.2 & one twintail trunk3 6.2,-8.0,1.0 -.8,0,-.5 42 2.2,1.7 & wait
one kilnback trunk3 4.2,-9.5,.7 0,0,.1 42 .8,2.2 7.0 & one reedhorn trunk4 3.6,-8.6,.3 .1,0,-.1 42 1.2,2.2 & wait
one tallwalker trunk3 18,-30,-4 .5,0,-1.2 42 1.6,2.2 & one ossar trunk3 2.2,-3.6,.25 -.05,0,-.2 42 .9,2.1 & wait
python3 tile.py out/elsewhere.png 950 2 out/spanneck.png out/twintail.png out/kilnback.png out/reedhorn.png out/tallwalker.png out/ossar.png
