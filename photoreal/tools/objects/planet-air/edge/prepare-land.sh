#!/bin/sh
# Land pages for the shots, made by one-world's bake.ts from the land's own code. W: work folder. One to two hours on 4 cores.
set -e; here=$(cd "$(dirname "$0")" && pwd); cd "$here/ext/one-world/world"
sed 's/^land=mars/land=moon/;s/^R=.*/R=1.7374e6/;s/^seed=.*/seed=9/;s#^pages=.*#pages=$W/moon#' shots/mars.rec > shots/moon.rec
sed 's/^lon=.*/lon=110/;s/^lat=.*/lat=-22/;s#^pages=.*#pages=$W/plume#;/^[fg][xy]=/d' shots/home.rec > shots/plume.rec
node bake.ts shots/coast.rec 4-16; node bake.ts shots/plume.rec 4-9; node bake.ts shots/mars.rec 4-16; node bake.ts shots/moon.rec 4-16
mkdir -p "$W/valley"; for l in 4 5 6 7 8 9 10 11; do ln -sf "$W/home/L$l.pg" "$W/valley/L$l.pg"; done; node bake.ts shots/valley.rec 12-15
P=../../planet-clouds; [ -f "$W/mars1152.f32" ] || node $P/land.ts 1152 "$W/mars1152.f32" mars
[ -f "$W/marsair/hist.f32" ] || $P/target/release/planet-clouds climate --world mars --land "$W/mars1152.f32" --out "$W/marsair" --nx 96 --days 10
