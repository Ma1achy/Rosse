#!/bin/sh
# clip.sh SKY_BIN GALAXY OUT FRAMES W H [step] [CHUNK]: every frame of the flight as linear light (OUT/cNNNN.lin.f16), then film.py makes the clip
T=$(cd "$(dirname "$0")" && pwd); cd "$T/../../.."; B=$1 G=$2 O=$3 N=$4 W=$5 H=$6 S=${7:-1} C=${8:-24}; mkdir -p "$O"; a=0
while [ $a -lt $N ]; do
  e=$((a + C * S)); [ $e -gt $N ] && e=$N; L=$(printf '%s/c%04d.npy' "$O" $((e - 1 - (e - 1 - a) % S)))
  if [ ! -f "$L" ]; then
    npx vite-node tools/objects/one-world/run.ts clip "$G" "$O" $N $a $e $W $H $S || exit 1
    J=$(ls "$O"/c*.json 2>/dev/null | grep -v discs); [ -n "$J" ] && node "$T/ground.ts" $J
    "$B" "$G" $(ls "$O"/c*.discs.json | sed 's/.discs.json//') 2>> "$O/sky.log" && python3 "$T/film.py" keep $(ls "$O"/c*.discs.json | sed 's/.discs.json//') || exit 1
  fi; a=$e
done
python3 "$T/film.py" develop "$O"
