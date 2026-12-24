#!/bin/sh
# sh plants.sh    what grows on the river banks, by ../planet-rivers/bank.ts, for the views used here
B=target/release/planet-effects; mkdir -p out; for v in gravel-bank:gravel torrent-bank:torrent lake-bank:gravel gravel-hand:gravel; do V=${v%%:*}; G=${v##*:}; f=out/$V-$G; [ -f $f.scene ] || { $B shot river x view=$V dump=$f.site plants=; node ../planet-rivers/bank.ts $G $f.site $f.scene; rm -f $f.site; }; done
# the wood of ../ground-close/wood.ts a little earlier in the year than the owner's (autumn .12 for .35), made from its own file
[ -f out/wood.scene ] || { mkdir -p out/early && sed 's/autumn: 0.35/autumn: 0.12/' ../ground-close/wood.ts > out/early/wood.ts && node out/early/wood.ts ../living-ground && mv out/early/out/wood.scene out/wood.scene; }
