# Full-size places one after another; what exists is skipped, so a stopped run goes on: sh finals.sh "names" [options]
n="$1"; shift; mkdir -p out/final; for q in $n; do [ -f out/final/$q.png ] || node run.ts out/final $q size=1920x1200 spp=18 "$@" 2>&1 | tail -1 | cut -c1-260; done >> out/finals.log
