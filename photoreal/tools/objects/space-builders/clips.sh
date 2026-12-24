#!/bin/sh
# clips.sh in|ride [frames] ["keys"]: an approach to the ship's door, or a ride through the valley, 24 frames a second, into out/clip-*.mp4. Frames that are there already are kept.
cd "$(dirname "$0")"; N=${2:-216}; D=out/clip-$1; mkdir -p $D
if [ $1 = in ]; then i=0; while [ $i -lt $N ]; do f=$(printf %04d $i); [ -f $D/$f.f32 ] || ./target/release/builders cycler $D/$f.f32 go=$(echo "scale=6;$i/($N-1)" | bc) clock=$(echo "scale=6;$i/24" | bc) seed=$i w=960 h=540 spp=6 calm=2 hold=1.0 bounces=3 wx=-.5 wy=-.5 wz=-1 far=1.1e7 $3 2>/dev/null; i=$((i+1)); done; EV=1.4
else M=$(ls $D 2>/dev/null | grep -c f32); ./target/release/builders ride $D/%04d.f32 frames=$N from=$M secs=$(echo "scale=3;$N/24" | bc) $3 2>/dev/null; EV=2.9; fi
python3 - $D $EV <<'P'
import sys, glob, os; sys.argv = sys.argv; D, ev = sys.argv[1], sys.argv[2]; import importlib.util, contextlib, io; q = importlib.util.spec_from_file_location('ours', 'develop.py'); develop = importlib.util.module_from_spec(q); q.loader.exec_module(develop)
from PIL import Image, ImageDraw, ImageFont
for i, f in enumerate(sorted(glob.glob(D + '/*.f32'))):
    o = f[:-4] + '.png'
    if not os.path.exists(o):
        with contextlib.redirect_stdout(io.StringIO()): develop.show(develop.read(f), o, ['ev=' + ev, 'seed=%d' % (i + 1)])
        a = Image.open(o); ImageDraw.Draw(a).text((14, a.height - 24), 'offline drawing', fill=(230, 230, 224), font=ImageFont.load_default(size=13)); a.save(o)
P
ffmpeg -y -loglevel error -framerate 24 -i $D/%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p out/clip-$1.mp4
