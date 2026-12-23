# Nebula census tools

Text: `docs/objects/nebula-census.md`. Laws `src/photometric/physics/nebular/chain.ts`, draw `census.ts`, tests `tests/unit/nebula-census.test.ts`.

| File | Does |
|---|---|
| `dump.ts` | lists every nebula of a galaxy and seed as JSON |
| `compare.py` | blurs and cuts ours as each survey does, prints the table |
| `charts.py` | one page of curves per galaxy, and two over all |
| `export.ts`, `render.cpp`, `picture.py`, `lineup.py` | scene to a file, CPU march, development, line-up at one scale |
| `frame.mjs` | one frame of the real renderer in software WebGPU |
| `check.ts`, `top.ts`, `timing.ts`, `probe.ts`, `try.ts` | stars formed over wanted; brightest regions by seed; time per step; quick looks |

"Before" was dumped from checkouts of `cloud/octree-base` and `cloud/variety` by small scripts not kept here; their results are in the note's table.
Python needs NumPy, SciPy, Matplotlib and Pillow.
