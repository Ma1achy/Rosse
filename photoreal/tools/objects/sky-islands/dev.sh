#!/bin/sh
# develops out/NAME.raw to out/NAME.png with the shared film step (../cinematic-light/develop.py). dev.sh NAME [key=value ...]
n=$1; shift; python3 "$(dirname "$0")/../cinematic-light/develop.py" out/$n.raw out/$n.png "$@"
