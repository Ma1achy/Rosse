#!/bin/sh
# Draws many views at once, one thread each (threads share no pages, so this is cheaper than many threads on one view).
# sh run.sh <dir> <scale> <spp> name name ...
d=$1; k=$2; s=$3; shift 3; printf '%s\n' "$@" | xargs -P 4 -I{} node "$(dirname "$0")/shoot.ts" {} --scale "$k" --spp "$s" --threads 1 --out "$d"
