#!/bin/sh
# every method on every place of the bench: sh bakeoff.sh "place ..." ; then python3 score.py grid,p1,...
B=${B:-./target/release/sky-light}
for p in ${1:-heap rim fog dusk field moon flash tower under dayline}; do x=; [ $p = flash ] && x=dark=1; o="w=240 h=168 spp=3 $x"; f="out/bench/$p.{}.lin"
  $B pic $p "$f" $o how=grid,now,oct,slab,bounce > /dev/null 2>&1
  for m in p1 fld; do [ $p = dayline ] || $B pic $p out/bench/$p.$m.lin $o how=grid by=$m > /dev/null 2>&1; done
  $B pic $p out/bench/$p.six.lin $o how=grid by=six most=16 > /dev/null 2>&1
  $B pic $p out/bench/$p.bounce1.lin $o how=bounce by=dark > /dev/null 2>&1; echo $p done
done
