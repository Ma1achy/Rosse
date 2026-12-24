#!/bin/sh
# clip.sh OUT.mp4 FRAMES: the roof opens; 300 s of clock in FRAMES frames at 24 a second, each from the clock alone. Light first, then the exposure: one smooth rule, less than the sky loses, so that night is seen to fall.
cd "$(dirname "$0")"; B=${BIN:-./target/release/instruments}; mkdir -p out/clip; rm -f out/clip/*.png; n=$2; i=0; while [ $i -lt $n ]; do t=$(python3 -c "print(300*$i/($n-1))"); f=$(printf out/clip/%04d $i); [ -s $f.f32 ] || $B dome $f.f32 w=1280 h=720 spp=8 bounces=2 calm=2 hold=0.8 t=$t 2>/dev/null; i=$((i+1)); done
seq 0 $((n-1)) | xargs -P 4 -I{} sh -c 'f=$(printf out/clip/%04d {}); python3 ../space-builders/develop.py $f.f32 $f.png ev=$(python3 -c "print(8.7+1.0*{}/('$n'-1))") grain=0.003 >/dev/null'
python3 -c "
import glob
from PIL import Image, ImageDraw, ImageFont
for f in glob.glob('out/clip/*.png'): i=Image.open(f).convert('RGB'); ImageDraw.Draw(i).text((18,i.height-32),'offline drawing. 300 s of the clock in 6 s',font=ImageFont.load_default(size=18),fill=(214,212,206)); i.save(f)"
ffmpeg -loglevel error -y -framerate 24 -i out/clip/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 17 "$1"
