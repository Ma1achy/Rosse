#!/bin/sh
# All tests, side by side. The slow finder tests get a process each. About a minute on four cores.
cd "$(dirname "$0")/tests" && O=$(mktemp -d) && export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1
f=test_finder.T.test_
printf '%s\n' "test_single test_surveys test_view" test_multi ${f}only_time_and_camera_matter ${f}rate_and_depth "${f}wide_pairs ${f}rng ${f}pairs_against_all ${f}drawn_and_hidden_share" "${f}primordial_default_off ${f}flight_is_smooth" |
  xargs -P 4 -I{} sh -c 'python3 -m unittest {} > "$0/$(echo {} | tr " ./" ___ | cut -c1-60)" 2>&1' "$O"
tail -n 4 "$O"/*; ! grep -lE "^(FAILED|Traceback)" "$O"/*
