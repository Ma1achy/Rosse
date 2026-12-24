#!/bin/sh
# shoot.sh all|NAME... [-- extra render keys] : draws shots of shots.txt into out/NAME.png
cd "$(dirname "$0")/.."; want=" "; more=""; while [ $# -gt 0 ]; do if [ "$1" = -- ]; then shift; more="$*"; break; fi; want="$want$1 "; shift; done
grep -v '^#' draw/shots.txt | while IFS='|' read -r n s k d; do case "$want" in *" all "*|*" $n "*) ./draw/target/release/little-draw "$s" "out/$n.f32" $k $more </dev/null && python3 draw/prints.py "out/$n.f32" "out/$n.png" $d;; esac; done
