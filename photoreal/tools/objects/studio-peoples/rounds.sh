# The three small rounds of every drawn place: sh rounds.sh OUT "ids". Outline, plain colour, light.
for m in black flat light; do SPP=${SPP:-5} SIZE=${SIZE:-400x250} sh draft.sh $1 $m "$2"; done
