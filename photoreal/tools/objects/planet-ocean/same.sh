#!/bin/sh
# same.sh COMMIT WORK [name...]: with both switches off, are places drawn exactly as at COMMIT (the branch this one started from)? Compares every bit.
c=$1; w=$2; shift 2; n=${*:-lagoon night-lamp vents under-ice methane}; r=$(git rev-parse --show-toplevel); mkdir -p $w/a $w/b
[ -d $w/then ] || git -C $r worktree add -q --detach $w/then $c || exit 1
(cd $w/then/photoreal/tools/objects/planet-ocean && cargo build -q --release 2>/dev/null) & cargo build -q --release 2>/dev/null & wait
for x in $n; do $w/then/photoreal/tools/objects/planet-ocean/target/release/planet-ocean dive $x --k 0.12 --ss 1 --out $w/a > /dev/null; target/release/planet-ocean dive $x --k 0.12 --ss 1 --out $w/b > /dev/null; cmp $w/a/$x.lin $w/b/$x.lin && echo "$x: same"; done
