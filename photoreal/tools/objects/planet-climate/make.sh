#!/bin/bash
# One world, start to end: plates, first climate, land worn by it, final climate and rivers.   ./make.sh WORLD [land cells a side, 512]
set -e; cd "$(dirname "$0")"; W=$1; N=${2:-512}; O=out/$W; B=target/release/planet-climate; mkdir -p $O/c0
$B record $W > $O/world.json; node globe.ts crust $O/world.json $O/crust.f32 128
$B climate $W --crust $O/crust.f32 --n 64 --years 7 --out $O/c0 > $O/c0/log
node globe.ts land $O/world.json $O/land.f32 $N $O/c0
$B climate $W --crust $O/land.f32 --n 128 --land $O/land.f32 --out $O | tee $O/log | grep -E "sea:|evapo|rivers"
