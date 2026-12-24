#!/bin/sh
# shot.sh NAME OUT.png [key=value ...]: one picture. Development: FILM="zone=.5 lens=90"
cd "$(dirname "$0")"; mkdir -p out; n=$1; o=$2; shift 2; ./target/release/small-animals shot "$n" "${o%.png}.raw" "$@" && sh dev.sh "${o%.png}.raw" "$o" $FILM
