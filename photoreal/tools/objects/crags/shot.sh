#!/bin/sh
# develops out/NAME.f32 into out/NAME.png with photo-real's camera
cd "$(dirname "$0")"; for n in "$@"; do python3 ../photo-real/camera.py "out/$n.f32" "out/$n.png" "${STOPS:-0}"; done
