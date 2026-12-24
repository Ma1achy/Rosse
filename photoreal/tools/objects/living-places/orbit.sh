#!/bin/bash
# The six places from orbit, over the same solved land: orbit.sh OUTDIR [height in m] [width] Clouds are left out so that the cover can be seen; CLOUD=0.8 brings them back.
o=$(realpath "$1"); alt=${2:-300000}; w=${3:-1600}; cd "$(dirname "$0")/../planet-climate" || exit 1; B=target/release/planet-climate; mkdir -p "$o"
while read -r n s x y m; do $B ground terra --land out/terra/land.f32 --site out/terra/$s.site --month $m --x $x --y $y --eye $alt --az 90 --el -74 --fov 44 --sunel 38 --sunaz 200 --haze 0.04 --cloud ${CLOUD:-0} --page 1024 --w $w --hh $((w * 5 / 8)) --ss 2 --out "$o/$n-orbit.f32" > "$o/$n-orbit.log" 2>&1 && SAT=.98 CON=.22 python3 develop.py "$o/$n-orbit.f32" "$o/$n-orbit.png" 0 eye 5772; done <<L
meadow temperate 0 0 6.5
taiga taiga 1120 -1920 6.2
savanna savanna 0 0 2.5
alpine alpine 720 0 6.8
rainforest tropic 0 0 3.5
tundra tundra 0 0 1.5
L
