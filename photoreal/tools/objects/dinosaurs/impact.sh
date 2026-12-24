#!/bin/sh
# impact.sh SECONDS [key=value ...]: the view of casts/last-day.cast with the plume over the horizon as the sky and as a second sun; out/last-day.png
cd "$(dirname "$0")"; t=$1; shift; o=out/last-day; D=../living-ground/draw/target/release/living-draw
./target/release/dinosaurs casts/last-day.cast $o "$@" > $o.log || exit 1
# the plume as a sun: warm light of about 2000 K from its middle, 303 degrees from east, 8 up
sed -e 's/^sun .*/sun 303 8/' -e '/^star /d' $o/view.txt > $o/view2.txt; echo 'star 1.9 .62 .10' >> $o/view2.txt
$D "$(cat $o/scene.txt)" $(cat $o/with.txt) $o/view.txt $o/day.raw $o/view2.txt $o/glow.raw && python3 impact.py ground $o/day.raw $o/glow.raw $o/both.raw "$t" 303 && python3 ../cinematic-light/develop.py $o/both.raw $o.png gain=${GAIN:-.12}
