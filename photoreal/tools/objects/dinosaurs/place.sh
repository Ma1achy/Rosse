#!/bin/sh
# place.sh NAME x,y ... [KEY=JSON ...]: a place of ages.ts as scene, view and land files in out/place
here=$(cd "$(dirname "$0")"; pwd); mkdir -p "$here/out/place" "$here/out/keep"; KEEP="$here/out/keep" node --import "$here/ages.ts" --import "$here/elsewhere/worlds.ts" "$here/../animals-2/place.ts" "$here/out/place" "$@"
