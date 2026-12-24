#!/bin/sh
# All films. Two streams at once; pictures come out in out/final. Needs ../others.sh, forms.ts and a build with --features others.
b=./out/film-bin; o=out/final; mkdir -p $o
(for f in deer-walk takeoff bell herd-slow tree detail walkers wind; do $b $f $o; done) > $o/a.log 2>&1 &
(for f in deer-flee fish sea-giant herd meadow deer-slow bird shoal jelly giant loose; do $b $f $o; done) > $o/b.log 2>&1 &
wait
for f in odd flock hover weed; do $b $f $o; done > $o/c.log 2>&1
