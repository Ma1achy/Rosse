#!/bin/bash
# Pictures of lands, two at a time.   ./shoot.sh OUT "name name" [key=value ...]   (each land is solved if its .bin is missing)
cd "$(dirname "$0")"; O=$1; L=$2; shift 2; mkdir -p $O out; export ARGS="$*" O; for l in $L; do echo $l; done | xargs -P ${JOBS:-2} -I{} sh -c '[ -f out/{}.bin ] || THREADS=4 ./target/release/niches land {} out/{} > out/{}.txt 2>&1; timeout 900 node dress.ts out/{} $O/{}.png $ARGS > $O/{}.log 2>&1; tail -1 $O/{}.log'
