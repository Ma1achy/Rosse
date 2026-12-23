#!/bin/bash
# Rain rises slowly from 130 to 1430 mm a year and the plants follow.   ./clip.sh OUT FRAMES [JOBS]
cd "$(dirname "$0")"; export O=$1 N=$2; mkdir -p $O; seq 0 $((N - 1)) | xargs -P ${3:-2} -I{} sh -c 'f=$(printf %03d {}); [ -f $O/$f.png ] || { THREADS=2 ./target/release/niches drift $O/$f {} $N > $O/$f.txt && node dress.ts $O/$f $O/$f.png size=960x540 spp=${SPP:-10} slow=1 clear=16 > $O/$f.log 2>&1; rm -f $O/$f.bin $O/$f.json $O/$f.raw; }'
ffmpeg -loglevel error -y -framerate 12 -i $O/%03d.png -c:v libx264 -crf 17 -pix_fmt yuv420p $O/rain.mp4
