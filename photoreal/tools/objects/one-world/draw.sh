#!/bin/sh
# draw.sh SKY_BIN GALAXY DIR name...: planet, sky and composition of prepared views, then a picture each
T=$(cd "$(dirname "$0")" && pwd); B=$1 G=$2 D=$3; shift 3; J= S=
for n in "$@"; do [ -f "$D/$n.json" ] && J="$J $D/$n.json"; S="$S $D/$n"; done
[ -n "$J" ] && node "$T/ground.ts" $J; "$B" "$G" $S; python3 "$T/picture.py" $S
