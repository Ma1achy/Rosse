#!/bin/sh
# Every view of the picture branch. sh finals.sh <dir>
cd "$(dirname "$0")"; d=$1; one() { node shoot.ts "$1" --scale "$2" --spp "$3" --threads 1 --out "$d"; }
{ for n in moon crater mars mercury sulphur carbon metal ice; do echo "$n 1 4"; done
  for n in moon-map crater-map mars-map mercury-map sulphur-map carbon-map metal-map ice-map moon-bands moon-gamma mars-gamma; do echo "$n 0.8 1"; done
  for n in S C X V E D A; do echo "asteroid-$n 0.5 4"; done; } | xargs -P 4 -L 1 sh -c 'node shoot.ts "$1" --scale "$2" --spp "$3" --threads 1 --out "$0"' "$d"
