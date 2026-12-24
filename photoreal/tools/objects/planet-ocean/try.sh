#!/bin/sh
# try.sh DIR NAME VIEW args...: one draft, renamed
d=$1; n=$2; v=$3; shift 3; mkdir -p $d/t-$n; ./target/release/planet-ocean isle $v --k 0.33 --ss 2 --err 1 --out $d/t-$n "$@" | grep drawn; python3 -W ignore ../cinematic-light/develop.py $d/t-$n/$v.npy $d/$n.png white=living $(cat $d/t-$n/$v.film) $EXTRA > /dev/null
