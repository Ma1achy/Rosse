#!/bin/sh
# Several views at once: some.sh OUT "names" sheet.png columns [key=value ...]
O=$1; N=$2; S=$3; C=$4; shift 4
echo $N | tr ' ' '\n' | xargs -P 3 -I{} node --disable-warning=ExperimentalWarning run.ts $O {} "$@" 2>&1 | cut -c1-200
python3 sheet.py $S $C $(for n in $N; do echo $O/$n.png; done)
