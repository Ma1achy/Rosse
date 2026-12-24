#!/bin/sh
# Scores, clips and sheets as shown in docs/one-light.md; about two hours on four cores.
B=${BIN:-target/release/one-light}
$B score w=320 spp=96 how=lean,choice >> out/score.tsv
$B film scene=lightning t=-0.03 dt=0.00833 n=60 w=640 aa=1 base=1 how=choice
$B film scene=town t=3.7 dt=0.041667 n=24 w=640 aa=1 base=1 how=choice
$B film scene=echo t=0.5 dt=0.25 n=80 w=640 aa=1 base=1 how=choice
$B film scene=wood t=0.5 dt=0.041667 n=72 w=640 aa=1 base=1 how=plan,choice
BIN=$B SPP=48 ./sheets.sh echo:3 galaxy:1.3 town:5 harbour:3.2 wood:6
BIN=$B SPP=96 ./sheets.sh dusk:1
