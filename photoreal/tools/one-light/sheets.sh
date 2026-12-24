#!/bin/sh
# The six sheets: truth, today's plan, the choice, and where the choice is off. sheets.sh [scene:exposure ...]
B=${BIN:-target/release/one-light}; W=960
for x in ${@:-galaxy:1.3 wood:6 town:5 harbour:3.2 rings:1.2 deep:5}; do
  n=${x%:*}; e=${x#*:}
  $B truth scene=$n w=$W spp=${SPP:-192} && $B score scene=$n w=$W spp=${SPP:-192} how=plan,choice > out/sheet-$n.tsv
  T=$(ls -t out/pic-$n-*-$W-truth.f32 | head -1); P=$(ls -t out/pic-$n-*-$W-plan.f32 | head -1); C=$(ls -t out/pic-$n-*-$W-choice.f32 | head -1)
  python3 sheet.py out/sheet-$n.png $W $e "$T" "$P" "$C"
done
