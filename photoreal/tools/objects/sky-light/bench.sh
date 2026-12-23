#!/bin/sh
# truths of the bench and the maps of what each pixel sees: sh bench.sh ; heavy: about 40 minutes on four cores
B=${B:-./target/release/sky-light}; mkdir -p out/bench
while read p n; do
  [ -f out/bench/$p.map.lin ] || $B map $p out/bench/$p.map.lin w=240 h=168
  [ -f out/bench/$p.truth.lin ] || $B truth $p out/bench/$p.truth.lin w=240 h=168 spp=$n
done <<L
heap 300
rim 300
fog 300
dusk 300
field 300
moon 200
flash 60
tower 100
under 50
L
