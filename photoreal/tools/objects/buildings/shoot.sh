#!/bin/sh
# shoot.sh FILE [film keys]: draws FILE.scene as FILE.view says, develops it to FILE.png
D="$(dirname "$0")"; F=$1; shift; "$D/../living-ground/draw/target/release/living-draw" $F.scene $F.view $F.raw && python3 "$D/film/develop.py" $F.raw $F.png "$@"
