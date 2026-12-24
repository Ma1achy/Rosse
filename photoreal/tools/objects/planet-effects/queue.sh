#!/bin/sh
# sh queue.sh [OUTDIR]    every picture of the images branch at full size: places with the light off and on, effects, lights of the day. About two hours on four cores.
o=${1:-out/final}; K="scale=0.84 pass=12"; B=${BIN:-out/bin5}; export BIN=$B
for p in forest canyon coast lava snow river; do sh batch.sh $o "$K" $p:new=1,as=$p-on $p:new=0,as=$p-off; done
sh batch.sh $o "$K" halo pillar spindrift sparkle shafts spray path glow-sea aurora night-cloud night embers devil rockfall geyser mirage pollen fireflies wet cloudlets under-moon-ring
for l in dawn dusk moon two; do sh batch.sh $o "$K" canyon:sky=$l,as=canyon-$l coast:sky=$l,as=coast-$l; done
sh batch.sh $o "$K" canyon:moon=0.62/0.2/1.02,as=canyon-eclipse forest:moon=0.62/0.2/1.02,as=forest-eclipse forest:sky=two,as=forest-two forest:sky=moon,as=forest-moon
sh batch.sh $o "$K" river:band=1,as=river-near-infrared river:band=2,as=river-thermal
