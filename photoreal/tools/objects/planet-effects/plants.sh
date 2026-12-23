#!/bin/sh
# sh plants.sh    what grows on the river banks, by ../planet-rivers/bank.ts, for the views used here
B=target/release/planet-effects; mkdir -p out; for v in gravel-bank:gravel torrent-bank:torrent lake-bank:gravel gravel-hand:gravel; do V=${v%%:*}; G=${v##*:}; f=out/$V-$G; [ -f $f.scene ] || { $B shot river x view=$V dump=$f.site plants=; node ../planet-rivers/bank.ts $G $f.site $f.scene; rm -f $f.site; }; done
