#!/bin/sh
# All tests, one process per file, side by side.
cd "$(dirname "$0")/tests" && rm -rf /tmp/ml-tests && mkdir -p /tmp/ml-tests
for t in ${*:-single multi finder surveys view}; do (timeout 300 python3 -m unittest test_$t > /tmp/ml-tests/$t 2>&1; echo "== $t"; tail -${TAIL:-30} /tmp/ml-tests/$t) & done; wait
