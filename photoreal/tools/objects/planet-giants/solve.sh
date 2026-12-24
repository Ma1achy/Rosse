#!/bin/sh
# Solve all column tables once, four single-thread workers.
export NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for k in "$@"; do for p in 0 1 2 3; do python3 columns.py $k $p 4 & done; wait; echo $k done; done
