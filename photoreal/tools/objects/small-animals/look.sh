#!/bin/sh
# look.sh RECORD FROM OUT.png [key=value ...]: a kind on a plain floor
cd "$(dirname "$0")"; mkdir -p out; n=$1; f=$2; o=$3; shift 3; ./target/release/small-animals look "$n" out/tmp-$$.raw from=$f "$@" && sh dev.sh out/tmp-$$.raw "$o" zone=${ZONE:-0} >/dev/null; rm -f out/tmp-$$.raw
