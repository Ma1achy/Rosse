#!/bin/sh
# truths of the bench (lightning is traced forward from the channel) and the maps of what each pixel sees: sh bench.sh ; heavy: about 40 minutes on four cores
B=${B:-./target/release/sky-light}; mkdir -p out/bench
while read p n; do
  [ -f out/bench/$p.map.lin ] || $B map $p out/bench/$p.map.lin w=240 h=168
  [ $p = flash ] && { [ -f out/bench/flash.truth.lin ] || $B flash flash out/bench/flash.truth.lin n=${n}000; continue; }
  [ -f out/bench/$p.truth.lin ] || $B truth $p out/bench/$p.truth.lin w=240 h=168 spp=$n
done <<L
heap 300
rim 300
fog 300
dusk 300
field 300
moon 200
flash 500
tower 200
under 120
dayline 100
L
