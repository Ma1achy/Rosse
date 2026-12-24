#!/bin/sh
# Truths, then every rival. bench.sh truth|score [scenes] ; results in out/score.tsv
S=${2:-galaxy,three,nebula,echo,lightning,dusk,wood,cave,town,harbour,rings,deep}
if [ "$1" = truth ]; then ${BIN:-target/release/one-light} truth scene=$S w=${W:-320} spp=${SPP:-96}; else ${BIN:-target/release/one-light} score scene=$S w=${W:-320} spp=${SPP:-96} how=${HOW:-plan,plan9,cache,cascade,probes,sampler,lean,choice} >> out/score.tsv; fi
