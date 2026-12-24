#!/bin/sh
# places.sh [NAME ...]: builds every place with the ground heights its cast stands on
cd "$(dirname "$0")"; while read -r n rest; do case " ${*:-$n} " in *" $n "*) ./place.sh "$n" $rest 2>&1 | tail -1 | cut -c1-90;; esac; done <<'L'
hell-creek middle=[20,45]
hell-creek-south middle=[10,15] open=0
jurassic-plain middle=[40,30]
jehol-lake
nesting-ground
fern-coast middle=[14,38]
inland-sea middle=[16,4]
old-rock middle=[13,5]
w34-river middle=[44,58]
w30-stones middle=[10,16]
ossar-town middle=[-10,40]
L
