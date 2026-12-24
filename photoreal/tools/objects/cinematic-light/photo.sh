#!/bin/sh
# Relit scenes of ../photo-real: photo.sh NAME OUT WIDTH SPP [film keys ...]. More light choices may be given as environment variables (EL, AZ, CLOUDS, WET, OFF, YAW, PITCH, LENS ...), which win over the scene's own.
# SUBJECT and IDEA are in cinematic-light.md. HIGH: rows (16:10 by default).
set -e; h=$(cd "$(dirname "$0")" && pwd); n=$1; o=$2; w=$3; s=$4; shift 4; d() { eval "[ -n \"\${$1+x}\" ] || export $1='$2'"; }; d HIGH $((w * 10 / 16)); film=""
case $n in
  storm-lake) k=c; d EL 13; d AZ 250; d CLOUDS 0.80,1500,900,0.05,2600,14,0,0,0.5,0.0005; d MOMENT 900,2900,900,300,0,500,0,350; d HAZE 3e-5; d CIRRUS 0; d LENS 35; d PITCH 5.5; film="zone=0.85 lens=35";;
  wood-shafts) k=b; d EL 33; d AZ 342; d HAZE 3e-3; d HAZETOP 60; d SHADE 0.03; d G 0.8; d LENS 35; d PITCH 6; film="zone=-0.5 lens=35";;
  wet-valley) k=a; d EL 12; d AZ 20; d WET 1; d CLOUDS 0.55,1500,900,0.05,2200,4,0,0,0.3,0; d HAZE 5e-5; d CIRRUS 0; d LENS 28; film="zone=0.6 lens=28";;
  *) echo "no scene $n"; exit 1;;
esac
${PHOTO:-$h/../photo-real/target/release/photo-real} $k $w $s "$o/$n${TAG}.f32" 2>/dev/null; python3 "$h/develop.py" "$o/$n${TAG}.f32" "$o/$n${TAG}.png" $film "$@"
