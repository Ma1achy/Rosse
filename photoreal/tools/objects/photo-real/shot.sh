#!/bin/sh
# shot.sh SCENE WIDTH SPP NAME [look] [detail] [step]: draw and develop into out/NAME.png
set -e; cd "$(dirname "$0")"; ./target/release/photo-real "$1" "$2" "$3" "out/$4.f32" "${5:-full}" "${6:-1}" "${7:-0}"; python3 camera.py "out/$4.f32" "out/$4.png" "${STOPS:-0}"
