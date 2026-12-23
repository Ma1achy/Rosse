#!/bin/sh
# sh draft.sh SCALE SAMPLES NAME...   pictures into work/
s=$1; n=$2; shift 2; for k in "$@"; do ./target/release/planet-weather draw $k work/$k.raw $s $n && python3 develop.py work/$k.raw work/$k.png; done
