#!/bin/sh
# films.sh: the four clips, one after the other
cd "$(dirname "$0")"; ./film.sh casts/run.cast f-run 2,24 film.gain=.31; ./film.sh casts/glide.cast f-glide 2,24 film.gain=.30; ./film.sh casts/walk.cast f-walk 4.5,24 film.gain=.31; ./film.sh casts/herd.cast f-herd 4,24 film.gain=.43
