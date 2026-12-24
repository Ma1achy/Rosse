"""Cheap sky against Monte Carlo, the numbers quoted in the design note. python3 validate.py [world:lam ...] writes rows to the cache; no argument merges and prints."""
import sys, glob, os
import numpy as np
import truth, cheap, globe as G
from worlds import *
CASES = ['earth:.44', 'earth:.55', 'earth:.65', 'mars:.44', 'mars:.65', 'titan:.55', 'venus:.55', 'jupiter:.55', 'dense:.45']
def world(n):
    if n != 'dense': return ALL[n]()
    w = earth(aod=.05); w.p0 = 1.013e6; w.name = 'Dense'; w.T = [[1.013e6, 300], [1e5, 230], [2e4, 210], [100, 220], [.01, 190]]; return w
def dome(n=9):
    z = np.radians(np.linspace(3, 85, n)); az = np.array([0, np.pi / 3, np.pi * 2 / 3, np.pi]); Z, A = np.meshgrid(z, az, indexing='ij'); return np.stack([np.sin(Z) * np.cos(A), np.sin(Z) * np.sin(A), np.cos(Z)], -1).reshape(-1, 3)
def run(case, spp=1500):
    n, l = case.split(':'); lam = float(l); w = world(n); L = layers(w, lam); o = np.array([0, 0, w.radius + 2.]); d = dome(); m = cheap.Sky(w, lam); h = cheap.Sky(w, lam, closure='hillaire'); rows = []
    for el in ((60, 20, 5, -4) if n in ('earth', 'mars') else (60, 20)):
        a = np.radians(el); s = np.array([np.cos(a), 0, np.sin(a)]); T, e = truth.radiance(w, lam, o, d, s, spp * (4 if el < 0 else 1), L=L); c = d @ s
        for name, k in (('far', c < .8), ('near', (c >= .8) & (c < .985))):
            if k.any():
                f = lambda x: 100 * (x.radiance(o, d, s)[0][k].mean() / T[k].mean() - 1); rows.append((f'{n} {lam:.2f} um', name, el, T[k].mean(), 100 * np.sqrt((e[k]**2).sum()) / T[k].sum(), f(m), f(h)))
    ag = truth.phase_curve(w, lam, n=2500, spp=20, L=L)[0]; rows.append((f'{n} {lam:.2f} um', 'albedo', 0, ag, 0, 100 * (cheap.phase_curve(m) / ag - 1), 100 * (cheap.phase_curve(h) / ag - 1))); np.save(f'{G.CACHE}/err-{case}.npy', np.array(rows, object), allow_pickle=True)
if __name__ == '__main__':
    if len(sys.argv) > 1: [run(c) for c in sys.argv[1:]]
    else:
        R = np.concatenate([np.load(f, allow_pickle=True) for f in sorted(glob.glob(f'{G.CACHE}/err-*.npy'))])
        for r in R: print(f'{r[0]:16s} {r[1]:7s} star {r[2]:4d}  truth {r[3]:9.3g}  noise {r[4]:4.1f} %  ours {r[5]:+6.1f} %  Hillaire {r[6]:+6.1f} %')
        far = np.array([r for r in R if r[1] == 'far'], object); np.savez(f'{G.CACHE}/errors.npz', rows=np.array([(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) for r in far], object))
