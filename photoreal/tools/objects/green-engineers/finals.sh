#!/bin/sh
# finals.sh [NAME ...] : the pictures of the document into out/final (all, or those named). About four minutes each on four cores.
cd "$(dirname "$0")"; mkdir -p out/final; [ -f out/rocket.txt ] || ../little-system/n ../little-system/draw/flight.ts 3 "$PWD/out/rocket.txt" > /dev/null
one() { n=$1; case " $want " in *" $n "*|"  ") ./one.sh "$n" "$2" "$3 calm=2 cap=14" "$4" && mv "out/$n.png" out/final/ ;; esac; }; want="$*"
one at-work-line-up lineup "w=1920 h=1200 spp=20" ev=1
one at-work-window window "w=1920 h=1200 spp=40" ev=1
one at-work-flag flag "w=1920 h=1200 spp=28" ev=1.4
one at-work-tree tree "w=1920 h=1200 spp=20" ev=1
one at-work-table table "w=1920 h=1200 spp=28" ev=1
one at-work-outside outside "w=1920 h=1200 spp=28" ev=1
one faces seven "w=2400 h=900 spp=22" ev=1
one kin kin "w=2400 h=1370 spp=18 fine=1.2" ev=1
one dials dials "w=1800 h=1350 spp=20" ev=1
one body one "seed=37 grey dress=suit pack face=grin at=-12,35,120 w=1800 h=1050 spp=24 lens=100 gap=0.75" ev=1
one suit one "seed=37 dress=suit hat=bowl pack face=grin pose=grin at=-12,35,120 w=1800 h=1050 spp=24 lens=98 gap=0.78" ev=1
