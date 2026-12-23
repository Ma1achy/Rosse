#!/bin/bash
# One move from orbit to standing height.   ./fly.sh NAME WORLD SITE MONTH [arguments for `fly`]
set -e; cd "$(dirname "$0")"; O=$1 W=$2 S=$3 M=$4; shift 4; B=${B:-target/release/planet-climate}; A="--land out/$W/land.f32 --site out/$W/$S.site --month $M"; X=0 Y=0; P=("$@"); for i in "${!P[@]}"; do [ "${P[$i]}" = --x ] && X=${P[$((i+1))]}; [ "${P[$i]}" = --y ] && Y=${P[$((i+1))]}; done
$B kinds $W $A --x $X --y $Y > out/$O.kinds; read -r K AU T H BARE DRY < <(grep -v '#' out/$O.kinds); node library.ts out/$O.liv $K $AU $T $H $BARE $DRY; mkdir -p out/$O; $B fly $W $A --lib out/$O.liv "$@" --out out/$O/f; rm -f out/$O.liv
