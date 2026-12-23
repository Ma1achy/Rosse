#!/bin/bash
# ppm to png, full colour, in out/
cd "$(dirname "$0")/out"; for f in "$@"; do ffmpeg -loglevel error -y -i $f.ppm $f.png; done
