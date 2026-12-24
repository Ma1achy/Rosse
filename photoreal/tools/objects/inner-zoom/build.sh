#!/bin/bash
# compiles the drawers and solves the atoms if they are missing
set -e; cd "$(dirname "$0")"; mkdir -p draw/bin; g++ -O3 -march=native -ffast-math -std=c++17 -o draw/sand draw/sand.cpp -lpthread
for p in water hide crowd; do g++ -O3 -march=native -ffast-math -std=c++17 -o draw/bin/$p draw/$p.cpp -lpthread; done; [ -f atoms.json ] || python3 atoms.py
