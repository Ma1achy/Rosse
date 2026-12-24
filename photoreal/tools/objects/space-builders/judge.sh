#!/bin/sh
# judge.sh ROUND PICTURE_BRANCH_DIR JUDGE_DIR : keeps a small copy of each picture of this round, and lays nameless copies out for a fresh judge
cd "$(dirname "$0")"; mkdir -p "$2/rounds" "$3/r$1"; i=0; for n in $(grep -v '^#' shots.txt | cut -d'|' -f1); do [ -f out/$n.png ] || continue; i=$((i+1)); python3 -c "
from PIL import Image; a=Image.open('out/$n.png'); a.resize((960,540),Image.LANCZOS).save('$2/rounds/$(printf %02d $1)-$n.png'); a.resize((1280,720),Image.LANCZOS).save('$3/r$1/$i.png')"; echo "$i=$n"; done
