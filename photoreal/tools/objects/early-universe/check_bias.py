"""Bias of haloes against the displaced matter in the same boxes, per mass bin.
usage: check_bias.py SIZE FINEST COARSEST Z SEEDS"""
import sys
import numpy as np
import cosmology as co
import web

size, lv, cl, z, seeds = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
edge, cell = 16.0, float(sys.argv[6]) if len(sys.argv) > 6 else 16.0
nb = int((size - 2 * edge) / cell)
e = edge + np.arange(nb + 1) * cell
lo = np.log10(co.mass_in(web.RADII[0] * web.spacing(lv))) + 0.15
bins = lo + 0.301 * np.array([0, 1, 2, 3, 5, 8])
C = [[] for _ in bins[1:]]
Mt = []
for s in range(seeds):
    H = web.halos([0] * 3, size, lv, 21 + s, coarsest=cl)
    i = web.alive(H, z)
    x = H.position(i, z)
    lm = np.log10(web.mass_now(H, i, z))
    ml = min(lv, 9)
    h = web.spacing(ml)
    n = int(size / h) + 10
    f = web.linear([-5] * 3, [n] * 3, ml, 21 + s)
    g = (np.arange(n) - 5) * h
    c = [np.floor((g.reshape([-1 if k == a else 1 for k in range(3)]) + f[a + 1] * co.growth(z) - edge) / cell).astype(int) for a in range(3)]
    ok = np.all([(v >= 0) & (v < nb) for v in c], 0)
    m = np.bincount(((c[0] * nb + c[1]) * nb + c[2])[ok], minlength=nb**3).astype(float)
    Mt.append(m.ravel())
    for a in range(len(bins) - 1):
        t = (lm >= bins[a]) & (lm < bins[a + 1])
        C[a].append(np.histogramdd(x[t], bins=[e] * 3)[0].ravel())
d = np.concatenate(Mt)
d = d / d.mean() - 1
for a, c in enumerate(C):
    c = np.concatenate(c)
    if c.sum() < 100:
        continue
    b = (d * (c / c.mean() - 1)).mean() / (d * d).mean()
    m = 10 ** ((bins[a] + bins[a + 1]) / 2 - 0.05)
    err = np.sqrt((d * d).mean() / c.mean() / len(d)) / (d * d).mean()
    print(f"z={z} logM={np.log10(m):.2f} n={int(c.sum())} b={b:.2f}+-{err:.2f} published={co.bias_tinker(m, z):.2f}")
