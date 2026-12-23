#!/bin/sh
# descent.sh: sixteen frames from 25,000 km to under the cloud base, one field, no cuts; then a sheet of them. The planet turns with the camera
mkdir -p $W/clip $W/final; $B draw --out $W/c192 --land $W/land4k.f32 --air $W/air_earth.bin --name de --frames ${N:-16} --lon -70.5 --lat 6.0 --alt 0.3 --fov 70 --pitch 14 --head 20 --el 42 --az 290 --w 960 --h 600 --spp 3 --cache $W/pg --pages 11000:3600,2400:2400,520:2400,115:2400:10,30:2000:14 2> $W/de.log
for f in $W/c192/de0*.lin; do python3 develop.py $f $W/clip/$(basename $f .lin).png --px .073 --ev .15; done; python3 sheet.py $W/final/descent.png 4 960 $W/clip/de0*.png
