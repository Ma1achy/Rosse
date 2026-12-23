#!/bin/bash
# the final batch: views, two globes, one view in three bands, the descent
cd "$(dirname "$0")"; A="rust=rust-shield" G="terra=100;15;285;14 rust=-190;-20;285;14" ./full.sh > out/full.log 2>&1
export KEEP=1; for b in 1 2; do out/full/bin draw terra folds --w 1600 --hh 1000 --cells 1024 --ss 2 --band $b >> out/full.log 2>&1; done
rm -f out/fly/*; out/full/bin fly 120 --w 800 --hh 500 --ss 2 --cells 768 > out/fly.log 2>&1
