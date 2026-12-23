"""Halo counts per rung of the mass ladder against Sheth & Tormen.
usage: check_halos.py SIZE FINEST COARSEST SEED [barrier0 barrier1 [x0 x1 x2]]"""
import sys
import numpy as np
import cosmology as co
import web

size, lv, cl, seed = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
if len(sys.argv) > 5:
    web.BARRIER = (float(sys.argv[5]), float(sys.argv[6]), 0.615)
if len(sys.argv) > 7:
    web.EXCLUDE = tuple(map(float, sys.argv[7:10]))
H = web.halos([0, 0, 0], size, lv, seed, coarsest=cl)
box = np.all((H.q >= 0) & (H.q < size), 1)
m = co.mass_in(web.RADII[0] * web.spacing(lv)) * 2.0 ** np.arange(1, 14)
for z in (0, 1, 3, 6, 10):
    i = web.alive(H, z)
    i = i[box[i]]
    M = web.mass_now(H, i, z)
    out = []
    for a in m:
        want = co.hmf_st(a, z) * size**3 * np.log(2)
        if want > 12:
            out.append(f"{np.log10(a):.1f}:{np.sum(abs(np.log2(M / a)) < 0.5) / want:.2f}")
    print("z", z, *out)
