#!/bin/sh
# clip.sh DIR OUT.mp4 FPS EV FOV [develop.py key=value ...]: develops every frame with one exposure rule and joins them. KEY=x holds the exposure still.
d=$1; o=$2; r=$3; ev=$4; fov=$5; shift 5; D=$(cd "$(dirname "$0")" && pwd)/../../one-world/world/develop.py
ls "$d"/*.lin | xargs -P 4 -I{} python3 "$D" {} {}.png ev=$ev fov=$fov ${KEY:+key=$KEY} "$@"
ffmpeg -y -loglevel error -framerate $r -pattern_type glob -i "$d/*.lin.png" -c:v libx264 -pix_fmt yuv420p -crf 17 -preset slow "$o"
