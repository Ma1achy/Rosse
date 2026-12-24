#!/bin/sh
# The two clips. Frames are developed while they are drawn; floats are removed as they are used.
set -e
R=./draw/target/release/rock-draw; S=${SIZE:-1280x800}
$R knock out/knock size=$S spp=${SPP:-10} fine=0.010 frames=0:156
python3 film/ears.py out/knock.ear out/knock.wav knock seconds=6.5
python3 film/reel.py sound knock 156 jobs=4 gain=-9 old=.22 span=48 note="real time"
$R knock out/slow size=$S spp=${SPP:-10} fine=0.010 frames=0:120 slow=8 from=0.48
python3 film/ears.py out/slow.ear out/slow.wav knock seconds=5 slow=8 from=0.48
python3 film/reel.py sound slow 120 jobs=4 gain=-9 old=.22 span=48 note="slowed 8 times; pitches kept"
$R wake out/wake size=$S spp=${SPP:-10} fine=0.008 frames=0:276 & python3 film/reel.py light wake 276 jobs=1 fix=${FIX:-2000} stops=0 white=3000 toe=1.5; wait
python3 film/ears.py out/wake.ear out/wake.wav step seconds=11.5 stir=2.2 chord=8.6
ffmpeg -y -loglevel error -i out/wake.mp4 -i out/wake.wav -c:v copy -c:a aac -b:a 192k -shortest out/wake-sound.mp4
