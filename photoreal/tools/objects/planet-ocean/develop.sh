#!/bin/sh
# develop.sh IN_DIR OUT_DIR view...: each view with the exposure and white balance a photographer would choose for it
i=$1; o=$2; shift 2; mkdir -p $o
for n in "$@"; do case $n in under|window) a="--auto 1";; glow|moon) a="--auto 1 --ev -0.9";; sunset|floes) a="--wb 0.6";; titan|red-dwarf) a="--wb 0.25";; lava) a="--auto 1 --ev -0.3 --wb 0.3";; hurricane*) a="--ev 0.35";; bloom*) a="--ev 0.9";; orbit*|trains*) a="--ev -0.2";; thick) a="--ev 0.3 --wb 0.6";; *) a="";; esac; python3 develop.py $i/$n.lin $o/$n.png $a $EXTRA; done
