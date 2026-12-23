"""Halo clustering and motion against linear theory with the published bias.
usage: check_clustering.py SIZE FINEST COARSEST Z MMIN SEEDS"""
import sys
import numpy as np
from scipy.spatial import cKDTree
import cosmology as co
import web

size, lv, cl, z, mn, seeds = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6])
r = np.array([4, 6, 9, 14, 20, 30.0])
want = co.growth(z)
lm = np.linspace(np.log(mn), np.log(3e15), 300)
nbar = np.trapezoid(co.hmf_st(np.exp(lm), z), lm)
b = np.trapezoid(co.hmf_st(np.exp(lm), z) * co.bias_tinker(np.exp(lm), z), lm) / nbar
DD = RR = N = 0
v2 = []
edge = 14.0
cats = []
for s in range(seeds):
    H = web.halos([0] * 3, size, lv, 21 + s, coarsest=cl)
    i = web.alive(H, z)
    x = H.position(i, z)
    ok = (web.mass_now(H, i, z) > mn) & np.all((x > edge) & (x < size - edge), 1)
    cats.append(x[ok])
    v2.append(H.velocity(i[ok], z) ** 2)
L = size - 2 * edge
n = sum(map(len, cats)) / seeds / L**3        # one mean for all boxes
rng = np.random.default_rng(1)
y = edge + rng.random((40000, 3)) * L
u = cKDTree(y)
rr = np.diff(u.count_neighbors(u, r)) / len(y) ** 2 * (n * L**3) ** 2
dd = np.mean([np.diff(cKDTree(x).count_neighbors(cKDTree(x), r)) for x in cats], 0)
dr = np.mean([np.diff(cKDTree(x).count_neighbors(u, r)) for x in cats], 0) * (n * L**3) / len(y)
xi = (dd - 2 * dr + rr) / rr
k = np.geomspace(1e-4, 30, 40000)
P = co.power(k) * co.growth(z) ** 2 * np.exp(-((k * 0.5) ** 2))
lin = np.array([np.trapezoid(P * k**3 * np.sinc(k * q / np.pi), np.log(k)) / 2 / np.pi**2 for q in np.sqrt(r[1:] * r[:-1])])
psi = np.sqrt(np.trapezoid(co.power(k) * k * co._tophat(k * 3) ** 2, np.log(k)) / 6 / np.pi**2)
print(f"z={z} n={sum(map(len, cats))} n/ST={n / nbar:.2f} b={b:.2f} r={np.round(np.sqrt(r[1:] * r[:-1]), 1)} xi={xi.round(3)} "
      f"b2xi={np.round(b * b * lin, 3)} v1d={np.sqrt(np.concatenate(v2).mean()):.0f} linear={co.H0 * co.E(z) / (1 + z) * co.growth_rate(z) * co.growth(z) * psi:.0f} km/s")
