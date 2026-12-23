#!/bin/sh
# tune.sh [fine]: map of the whole planet as a satellite picture, its layers, and its statistics
cargo build --release 2>&1 | grep -E "^error" -A9 | head -30
cargo build --release 2>/dev/null || exit 1
[ -n "$1" ] && $B fine --out $W/c192 --w ${FW:-1536} --fine ft.f32 2>&1 | grep page
$B map --out $W/c192 --fine ft.f32 --land $W/land4k.f32 --w 3200 2>/dev/null; python3 gray.py $W/c192/map.f32 3200 $W/gray.png $W/lay.png; python3 spectrum.py $W/c192/map.f32:3200 | cut -c1-170
python3 -c "
from PIL import Image; a=Image.open('$W/gray.png'); a.resize((1600,800),1).save('$W/g.png'); a.crop((300,850,1900,1500)).save('$W/gc.png'); a=Image.open('$W/lay.png'); a.resize((1600,800),1).save('$W/l.png')"
