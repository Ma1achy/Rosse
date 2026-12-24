#!/bin/sh
# one.sh NAME SCENE "render keys" "develop keys" : one picture into out/NAME.png
cd "$(dirname "$0")/.."; ./draw/target2/release/little-draw "$2" "out/$1.f32" $3 </dev/null && python3 draw/prints.py "out/$1.f32" "out/$1.png" $4
