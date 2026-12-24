#!/bin/sh
# rest.sh   everything after the first sheet, one after another; stops nowhere, skips what is there
while pgrep -f "kinds.sh out/k3" > /dev/null; do sleep 3; done
export BIN=out/wr; for k in ci-fib ci-unc ci-spi ci-flo cc sc-per sc-opa sc-und; do rm -f out/k3/$k.png; done
OPT="rough=1.6 tol=0.004 vox=0.85" ./kinds.sh out/k3 960 600 1 ci-fib ci-unc ci-spi ci-flo cc sc-per sc-opa sc-und
./heroes.sh out/h; ./worlds.sh out/worlds; rm -rf out/f-day; ./clips.sh day storm front deck snow
