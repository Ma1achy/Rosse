#!/bin/sh
# finals.sh DIR: captioned full-size pictures into DIR
cd "$(dirname "$0")"; c(){ [ -f out/$1.png ] && python3 caption.py out/$1.png "$D/$2.png" "$3"; }; D=$1
c peak 01-mountain-top "Mountain top at blue hour, Sun 6 degrees down: a 10 m mirror of small ones, a 5 m mirror, two great lenses, a sun tower"
c valley 02-valley-of-dishes "Bowls of 25 m on three arms, drawn close together, all turned by one clock"
c mirror 03-great-mirror "A 10 m mirror of six-sided pieces at dusk, house left away; the pieces are at rest, tilted by .003 rad"
c probe 04-ringed-giant "A probe by a ringed giant, 9.5 au from its star, turned from home to look"
c sight 05-midsummer "Midsummer sunrise along two files of stones, 69 m to the far mark"
c conch 06-stone-horn "By sound: a horn of stone, coiled, that listens to one mountain. Its people have no eyes"
c crown 07-pole-crown "By charge: rings of poles that feel a storm"
c kite 08-eye-above-cloud "Under a shut sky: the first eye above a cloud that never parts"
c well 09-bowl-of-cold "By warmth: a gilded bowl among cold lips, on ice, the sister world rising"
c dusk 10-craft-at-dusk "Sun 15.5 degrees down, open for 4 s: short lines are craft in orbit"
c long 11-long-exposure "The same sky, open for 240 s: the stars turn, the craft are lost"
