#!/bin/sh
# Everything the shots read that is not land: weather of three days, airs, cloud grains, winds. W: work folder. About 15 minutes on 4 cores.
set -e; cd "$(dirname "$0")"; P=../../planet-clouds; (cd $P && cargo build --release); cargo build --release; C=$P/target/release/planet-clouds
[ -f $W/land1152.f32 ] || node $P/land.ts 1152 $W/land1152.f32
for a in home dawn mars young; do [ -f $W/$a.air ] || python3 airs.py $a $W/$a.air; done; [ -f $W/grains.f32 ] || python3 grains.py $W/grains.f32
for d in 26:c192 32:d32 38:d38; do o=$W/${d#*:}; [ -f $o/hist.f32 ] || $C climate --land $W/land1152.f32 --out $o --nx 192 --days ${d%%:*}; [ -f $o/fine.f32 ] || $C fine --out $o --w 2048; done
[ -f $W/d38/f33g.f32 ] || $C fine --out $W/d38 --w 2048 --hours 33 --fine f33g.f32; [ -f $W/d32/f36.f32 ] || $C fine --out $W/d32 --w 2048 --hours 36 --fine f36.f32
for s in valley storm coast young; do target/release/world wind shots/$s.rec; done
