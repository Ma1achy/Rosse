# Full pictures, one after another: sh finals.sh OUT "id/view id/view"
for q in $2; do i=${q%/*}; v=${q#*/}; node run.ts $1 $i $v as=$i-$v size=${SIZE:-1600x1000} spp=${SPP:-32} threads=4 2>&1 | grep -v '^ *at ' | tail -1 | cut -c1-300; done
