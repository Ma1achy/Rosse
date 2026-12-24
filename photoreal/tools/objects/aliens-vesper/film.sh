# One clip: frames in lots, one exposure for all, then H.264. sh film.sh NAME FRAMES [size=800x500] [spp=8]
n=$1; f=$2; shift 2; i=0; while [ $i -lt $f ]; do node clip.ts $n $i $((i+24)) "$@" || exit 1; i=$((i+24)); done
python3 develop.py out/clip-$n && ffmpeg -loglevel error -y -framerate 24 -i out/clip-$n/f%04d.png -c:v libx264 -crf 19 -pix_fmt yuv420p out/$n.mp4 && ls -la out/$n.mp4
