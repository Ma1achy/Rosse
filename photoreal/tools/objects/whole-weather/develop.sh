#!/bin/sh
# develop.sh IN.lin OUT.png [expo]   the shared camera of sky-light; exposure and field of view from the note beside the picture
e=${3:-$(cut -d'|' -f2 $1.txt 2>/dev/null)}; f=$(cut -d'|' -f8 $1.txt 2>/dev/null); python3 ../sky-light/camera.py $1 $2 expo=${e:-1} fov=${f:-60} $4 $5
