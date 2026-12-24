# Small fast pictures: sh draft.sh OUT mode "id id ..." [options]. Two at a time.
o=$1; m=$2; for q in $3; do echo $q; done | xargs -P 2 -I{} sh -c "node run.ts $o {} far mode=$m as={}-$m size=${SIZE:-640x400} spp=${SPP:-10} threads=2 $4 2>&1 | grep -v '^ *at ' | tail -2 | cut -c1-330"
