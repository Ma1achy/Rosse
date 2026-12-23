#!/bin/bash
# full.sh : every picture at full size into out/full; meant for the background. SS samples a side.
cd "$(dirname "$0")"; mkdir -p out/full; O="--w 1600 --hh 1000 --cells 1024 --ss ${SS:-2} $X"; B=target/release/planet-geology; cp $B out/full/bin; B=out/full/bin; export KEEP=1
d(){ $B draw "$@" 2>&1 | grep --line-buffered -v globe; }
for v in ${V-belt-100km,belt-10km,belt-1km canyon,canyon-stand arc rift folds chain coast inselberg salt arch spring frost}; do d terra $v $O; done
if [ -z "${V-}" ]; then d terra belt-stand $O --look 20 --back 1200; fi   # spot chosen by eye
for a in ${A-rime=ice,ice-low anvil=craters,craters-stand forge=forge-mountain rust=rust-shield}; do d ${a%%=*} ${a#*=} $O; done
P="--n 1024 --w 1600 --hh 1600 --ss 3"; if [ -n "$G" ]; then for a in $G; do d ${a%%=*} "orbit:${a#*=}" $P; done; else for a in "terra=100;15;285;14" "rust=-190;-20;285;14" "forge=20;10;285;12" "rime=20;10;285;12" "anvil=20;10;285;12" "ember=75;10;285;16"; do d ${a%%=*} "orbit:${a#*=}" $P; done; fi
