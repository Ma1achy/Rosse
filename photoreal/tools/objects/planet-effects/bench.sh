#!/bin/sh
# sh bench.sh: the table of ways in four places, then the chosen way with coarser and finer cells and fewer and more rays. Results in out/bench/.
B=${BIN:-target/release/planet-effects}; mkdir -p out/bench
for p in snow canyon river forest lava coast; do $B bench $p scale=0.5 fw=756 points=1000 > out/bench/$p.txt 2>&1; done
for p in canyon forest; do for g in 0.03 0.06 0.12 0.24; do for n in 64 128 256; do $B bench $p scale=0.5 fw=480 points=800 only=1 moves=1 grow=$g rays=$n > out/bench/sweep-$p-$g-$n.txt 2>&1; done; done; done
