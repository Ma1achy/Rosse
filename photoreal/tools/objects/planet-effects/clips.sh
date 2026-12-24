#!/bin/sh
# sh clips.sh [OUTDIR]    three clips: a slow move through a wood, light under water, a tree and grass in the wind with dapples. grove.ts must be writing out/grove meanwhile (or before).
o=${1:-out/clips}; B=${BIN:-out/bin5}; mkdir -p $o
film() { n=$1; fps=$2; f=$(python3 - $o/$n <<P
import sys, glob, numpy as np; sys.path.insert(0, 'py'); import film as F
e = [F.meter(*F.D.load(p))[0] for p in sorted(glob.glob(sys.argv[1] + '/*.raw'))[::8]]; print(round(float(np.mean(e)), 3))
P
); ls $o/$n/*.raw | xargs -P 4 -I{} sh -c 'CALM=.45 OMP_NUM_THREADS=1 python3 py/calm.py {} && OMP_NUM_THREADS=1 python3 py/film.py {} $(echo {} | sed s/raw$/png/) fixed='"$f"' > /dev/null'; ffmpeg -y -loglevel error -framerate $fps -i $o/$n/%04d.png -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart $o/$n.mp4; }
[ -f $o/move.mp4 ] || { $B clip move:forest $o/move frames=60 scale=0.5 pass=8 && film move 24; }
[ -f $o/water.mp4 ] || { $B clip water $o/water frames=72 scale=0.5 pass=6 view=gravel-hand && film water 24; }
[ -f $o/wind.mp4 ] || { $B clip wind $o/wind frames=60 scale=0.5 pass=8 && film wind 24; }
