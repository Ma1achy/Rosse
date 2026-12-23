#!/bin/sh
# speed against error: the grid with fewer passes, wider cells, other starts. Then: python3 curves.py
B=${B:-./target/release/sky-light}
for p in heap rim dusk fog; do o="w=240 h=168 spp=3 how=grid"; mkdir -p out/curve
  for k in 1 2 4 8 16 32; do $B pic $p out/curve/$p.cold$k.lin $o by=cold most=$k; $B pic $p out/curve/$p.six$k.lin $o by=six most=$k; done
  for c in 1 2 4; do $B pic $p out/curve/$p.cell$c.lin $o cell=$c; done
  for t in 0.1 0.01 0.003; do $B pic $p out/curve/$p.tol$t.lin $o tol=$t; done
  for f in 0.25 0.5 1 2; do $B pic $p out/curve/$p.fine$f.lin $o fine=$f; done
  for k in 0 1 3 6; do $B pic $p out/curve/$p.near$k.lin $o near=$k fine=0.5; done
done 2>&1 | grep -E "block|grid" | paste - - > out/curve.log
