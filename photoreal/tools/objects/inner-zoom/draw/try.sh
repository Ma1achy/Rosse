#!/bin/bash
# a small look at every stage of the sand: try.sh <folder> [stages]
set -e; here=$(cd "$(dirname "$0")"; pwd); g++ -O3 -march=native -ffast-math -std=c++17 -o $here/sand $here/sand.cpp -lpthread
out=$1; shift; list=${@:-"100000,light,6 10000,light,24 1200,light,32 1200,sem,2 200,sem,2 30,sem,2 5,sem,2 0.8,sem,2 0.1,sem,2"}; fs=""
for a in $list; do IFS=, read f m n <<< "$a"; s=$(date +%s.%N); timeout 40 $here/sand $out/$m$f.f 320 240 $f $m $n $([ $f = 100000 ] && echo 45 || echo 0) $(python3 -c "print($f*.01)") 28 150 2>/dev/null || echo "$a: out of time"; echo "$a $(python3 -c "import time;print(round(time.time()-$s,1))") s"; fs="$fs $out/$m$f.f"; done
python3 $here/sheet.py $out/a.png 3 $fs
