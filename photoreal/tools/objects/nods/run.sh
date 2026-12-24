#!/bin/sh
# run.sh NAMES "render keys" : draws the named shots of shots.txt (all if NAMES is -) into out/NAME.png, JOBS (3) at a time, as shapes grow on one core
cd "$(dirname "$0")"; mkdir -p out; export WANT="$1" KEYS="$2"
grep -v '^#' shots.txt | tr '\n' '\0' | xargs -0 -P "${JOBS:-3}" -I{} sh -c 'IFS="|"; set -- $1; IFS=" "; n="$1"; k="$2"; d="$3"; case " $WANT " in " - "|*" $n "*) ;; *) exit 0;; esac; "${NODS:-draw/target/release/nods}" "${n%@*}" "out/$n.f32" $k $KEYS && python3 ../space-builders/develop.py "out/$n.f32" "out/$n.png" $d | cut -c1-150 && rm "out/$n.f32"' _ {}
