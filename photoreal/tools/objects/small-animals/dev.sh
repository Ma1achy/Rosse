#!/bin/sh
# light to picture: dev.sh in.raw out.png [key=value ...], through the shared developing step
exec python3 "$(dirname "$0")/../cinematic-light/develop.py" "$@"
