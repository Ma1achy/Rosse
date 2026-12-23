#!/bin/sh
# Quick look: sh look.sh a,b,c [cols] [width] [more draw.ts options]. Small pictures into out/t, one sheet out/s.png
n=$1; c=${2:-2}; w=${3:-900}; [ $# -ge 3 ] && shift 3 || shift $#
node ../land-kinds/draw.ts "$n" --book scenes.ts --scale 0.4 --spp 2 --n 512 --out out/t "$@" 2>&1 | grep -vE '^$' | cut -c1-420 | head -60
python3 ../land-kinds/sheet.py out/s.png "$c" "$w" $(echo "$n" | tr , '\n' | sed 's#\(.*\)#out/t/\1.png#')
