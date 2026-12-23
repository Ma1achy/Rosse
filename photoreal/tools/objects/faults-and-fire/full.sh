#!/bin/bash
# full.sh "views" : full-size pictures, one after the other with every thread; meant for the background
cd "$(dirname "$0")"; mkdir -p out/bin; B=out/bin/ff-$$; cp target/release/faults-and-fire $B; export KEEP=1; for v in $1; do $B draw $v --w ${W:-1600} --hh ${H:-1000} --ss ${SS:-2} --cells ${C:-1024} $2 > out/$v.log 2>&1; grep -E 'drawn|panick' out/$v.log; ./png.sh $v; done; echo full done
