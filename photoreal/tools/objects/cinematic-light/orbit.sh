#!/bin/sh
# Sunrise from orbit over cloud, by ../planet-clouds (its README says how to make W): orbit.sh OUT WIDTH HEIGHT [film keys]   The sun's disc is set where the sun is, at its true brightness, dimmed by nothing: it stands clear of the air.
set -e; h=$(cd "$(dirname "$0")" && pwd); o=$1; w=$2; t=$3; shift 3; cd "$h/../planet-clouds"; : "${LON:=-69.5}" "${LAT:=4}" "${HEAD:=72}" "${PITCH:=-24}" "${EL:=-6}" "${AZ:=85}" "${FOV:=45}" "${ALT:=380}"
[ -n "$REUSE" ] || target/release/planet-clouds draw --lon $LON --lat $LAT --alt $ALT --fov $FOV --pitch $PITCH --head $HEAD --el $EL --az $AZ --pages ${PAGES:-1900:2000:1300,700:2400:1000} --sun ${SUN:-1900:800:40:18:1300} --w $w --h $t ${MORE} --out $W/c192 --land $W/land4k.f32 --air $W/air_earth.bin --name sunrise$TAG
python3 "$h/sun.py" $W/c192/sunrise$TAG.lin "$o/orbit-sunrise$TAG.npy" $FOV $PITCH $HEAD $EL $AZ; python3 "$h/develop.py" "$o/orbit-sunrise$TAG.npy" "$o/orbit-sunrise$TAG.png" "$@"
