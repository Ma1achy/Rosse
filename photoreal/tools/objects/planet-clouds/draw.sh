#!/bin/sh
# draw.sh NAME PX(deg a pixel) EV options...   W: work folder, B: the program, M: weather folder, AIR: air tables
n=$1; px=$2; ev=$3; shift 3
$B draw "$@" --out ${M:-$W/c192} --land $W/land4k.f32 --air ${AIR:-$W/air_earth.bin} --name $n && python3 develop.py ${M:-$W/c192}/$n.lin $W/$n.png --px $px --ev $ev $DEV
