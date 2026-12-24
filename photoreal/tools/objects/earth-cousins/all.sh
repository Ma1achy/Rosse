#!/bin/bash
# all.sh OUT: every picture of the images branch, in order: views, full-size frames, sheets, bands, clips. Hours on four cores. Finished files are kept: run it again to go on.
H=$(cd "$(dirname "$0")" && pwd); O=$1; mkdir -p "$O/v" "$O/full" "$O/kin" "$O/seeds" "$O/isle" "$O/clips"; todo() { for n in $1; do [ -f "$O/$2/$n.png" ] || echo "$n"; done; }
V=$(for w in goldlea stilt fowlisle ember deepair longwinter; do for v in close eye wide; do echo $w-$v; done; done); L=$(todo "$V" v); [ -z "$L" ] || "$H/queue.sh" "$O/v" 1600 1000 14 $L
L=$(todo "${FULL:-goldlea-eye stilt-eye fowlisle-wide}" full); [ -z "$L" ] || "$H/queue.sh" "$O/full" 3024 1890 14 $L
for b in 1 2; do [ -f "$O/v/band$b.png" ] || { { cat "$O/v/goldlea-eye.view"; printf 'size 1200 750\nspp 10\nband %s\nthreads 4\n' $b; } > "$O/v/band$b.view"; "$H/../living-ground/draw/target/release/living-draw" "$O/v/goldlea-eye.scene" "$O/v/band$b.view" "$O/v/band$b.raw" "$O/v/goldlea-eye.ani" | tail -1; python3 "$H/../living-ground/develop.py" "$O/v/band$b.raw" "$O/v/band$b.png" 0 0 .22 $([ $b = 2 ] && echo 2 || echo 0) 1; }; done
[ -f "$O/kin/kin-herb.png" ] || { node "$H/sheet.ts" "$O/kin" kin; "$H/rows.sh" "$O/kin" 1 20 kin-deer kin-bird kin-tree kin-herb; }
[ -f "$O/seeds/seeds-herb.png" ] || { node "$H/sheet.ts" "$O/seeds" stilt; "$H/rows.sh" "$O/seeds" 1 16 seeds-beast1 seeds-beast2 seeds-beast3 seeds-bird seeds-tree seeds-herb; }
[ -f "$O/isle/seeds-graze2.png" ] || { node "$H/sheet.ts" "$O/isle" fowlisle; "$H/rows.sh" "$O/isle" 1 16 seeds-graze1 seeds-graze2; }
for c in "stilt eye" "fowlisle eye" "deepair wide"; do set -- $c; [ -f "$O/clips/$1-$2.mp4" ] || "$H/clip.sh" "$O/clips" $1 $2 48 go=1 reach=150 herb=26; done
