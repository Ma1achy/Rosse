#!/bin/sh
# shoot.sh FILE [film keys]: draws FILE.scene, develops it, names what is on it when FILE.json is there.
D="$(dirname "$0")"; F=$1; shift; "$D/../buildings/shoot.sh" "$F" "$@" && { [ -f "$F.json" ] && python3 "$D/../buildings/label.py" "$F.png" "$F.png" "$F.json"; rm -f "$F.scene" "$F.raw"; true; }
