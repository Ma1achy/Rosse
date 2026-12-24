#!/bin/sh
# round.sh N names...: full-size pictures of a judged round, one after another
cd "$(dirname "$0")"; r=$1; shift; for n in "$@"; do z=$(case $n in peacock) echo -.45;; bee) echo .1;; chafer) echo .3;; moth) echo -1.5;; ants) echo .1;; snail) echo -.1;; *) echo -.1;; esac); FILM="contrast=1.5 grain=.003 glare=.02 zone=$z" sh shot5.sh $n out/r$r-$n.png w=1600 spp=${SPP:-64}; done
