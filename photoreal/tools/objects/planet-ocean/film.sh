#!/bin/sh
# film.sh OUT SKIES WIDTH SS TIER FRAMES FPS shot...: a clip of each shot, one exposure throughout; EXTRA goes to the program
o=$1; s=$2; w=$3; q=$4; k=$5; n=$6; f=$7; shift 7; d=$(dirname $0); mkdir -p $o/f; for v in "$@"; do ${B:-$d/target/release/planet-ocean} coast $v --w $w --ss $q --tier $k --frames $n --fps $f --skies $s --out $o/f $EXTRA > $o/f/$v.log 2>&1; python3 $d/photo.py --clip $o/f $v && ffmpeg -loglevel error -y -framerate $f -i $o/f/$v-%04d.png -c:v libx264 -crf ${CRF:-17} -pix_fmt yuv420p $o/$v.mp4 && rm -f $o/f/$v-????.lin; done
