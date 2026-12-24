#!/bin/bash
# A picture from the ground: asks the climate which plants live there, grows them, draws.   ./shot.sh OUT WORLD SITE MONTH [arguments for `ground`]
set -e; cd "$(dirname "$0")"; O=$1 W=$2 S=$3 M=$4; shift 4; B=${B:-target/release/planet-climate}; A="--land out/$W/land.f32 --site out/$W/$S.site --month $M"; X=0 Y=0; P=("$@"); for i in "${!P[@]}"; do [ "${P[$i]}" = --x ] && X=${P[$((i+1))]}; [ "${P[$i]}" = --y ] && Y=${P[$((i+1))]}; done
$B kinds $W $A --x $X --y $Y > out/$O.kinds; grep '#' out/$O.kinds || true; read -r K AU T H BARE DRY < <(grep -v '#' out/$O.kinds); node library.ts out/$O.liv $K $AU $T $H $BARE $DRY | sed "s/^/$T $H: /"
$B ground $W $A --lib out/$O.liv "$@" --out out/$O.f32; SAT=${SAT:-.98} CON=${CON:-.22} python3 develop.py out/$O.f32 out/$O.png ${EV:-0} eye $K; rm -f out/$O.liv
