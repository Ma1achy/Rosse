#!/bin/bash
# try.sh "views" "options" : quick pictures, two at a time, for looking at while working
cd "$(dirname "$0")"; export KEEP=1 THREADS=${T:-2}; one(){ timeout ${LIM:-100} target/release/faults-and-fire draw $1 --w ${W:-800} --hh ${H:-500} --ss ${SS:-1} --cells ${C:-512} $2 > out/$1.log 2>&1 || echo "$1 FAILED $(tail -2 out/$1.log)"; grep -E 'drawn|panick' out/$1.log; ./png.sh $1; }; export -f one; printf '%s\n' $1 | xargs -P ${J:-2} -I{} bash -c "one {} '$2'"
