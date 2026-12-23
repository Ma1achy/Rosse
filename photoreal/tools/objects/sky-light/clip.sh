#!/bin/sh
# noon to night in one scene, light carried on from frame to frame with two passes a frame: sh clip.sh [frames] ; then the film and the flicker measure
B=${B:-./target/release/sky-light}; N=${1:-160}; $B clip out/clip frames=$N w=${W:-768} h=${H:-432} spp=2 passes=2 && python3 clipfilm.py out/clip out/day-to-night.mp4 && python3 flicker.py out/clip
