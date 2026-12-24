#!/bin/sh
# isle.sh DIR name...: light to pictures by the shared developing step (../cinematic-light/develop.py), with each view's own exposure (DIR/name.film)
d=$1; shift; for n in "$@"; do python3 -W ignore ../cinematic-light/develop.py $d/$n.npy $d/$n.png white=living $(cat $d/$n.film) $EXTRA; done
