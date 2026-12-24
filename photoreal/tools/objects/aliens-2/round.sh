# One judged round: the places, then faces.
bash batch.sh "gorge shade plain garden edge" size=1200x750 spp=${1:-14}; for f in "threestep -60" "glazier -40" "lampfisher -55" "moorling -50" "weir 120"; do set -- $f; node run.ts out study n=$1 part=face az=$2 as=face-$1 size=1000x625 spp=16 zoom=24 >> out/batch.log 2>&1; done; echo all >> out/batch.log
