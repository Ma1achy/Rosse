"""Finds places on the valley's map that show one condition each, for the eye-height pictures.   python3 spots.py IN"""
import sys, numpy as np
from scipy.ndimage import uniform_filter as uf
a = np.fromfile(sys.argv[1] + '.f32', '<f4'); n, dx = int(a[0]), a[1]; K = 'h t f r n beam cold snow soil wind hum pond tree shrub herb moss bare kt ks kh gx gy cr cg cb'.split(); M = {k: uf(v, 3) for k, v in zip(K, a[2:].reshape(-1, n, n))}
s = np.hypot(M['gx'], M['gy']); X = (np.arange(n) + .5) * dx - n * dx / 2
W = {'stream wood': (M['tree'] > .5) * (s < .25) * uf(1. * (M['f'] > 7.5), 3) * (M['t'] > 5), 'lime meadow': (M['r'] > 7.6) * M['herb'] * (s < .6) * (M['snow'] < 5), 'shaded side': (M['beam'] < .62) * M['tree'] * (s < .75), 'sunny side': (M['beam'] > .98) * (M['tree'] + M['shrub']) * (s > .3) * (s < .6), 'tree line': np.exp(-((M['tree'] - .3) / .15) ** 2) * (s < .4) * (M['t'] < 6), 'snow bed': np.exp(-((M['snow'] - 9.6) / .5) ** 2) * (M['moss'] + M['herb']) * (s < .4), 'wet flush': (M['f'] > 7.6) * (M['tree'] < .05) * M['herb'] * (s > .05) * (s < .3) * (M['snow'] < 7.5), 'crest': (M['wind'] > .9) * M['herb'] * (s < .35) * (M['snow'] < 8)}
for k, w in W.items():
    w = w * 1.; w[:40] = w[-40:] = 0; w[:, :40] = w[:, -40:] = 0
    for _ in range(4):
        j, i = np.unravel_index(np.argmax(w), w.shape); print(k, f'{w[j, i]:.2f} x {X[i]:.0f} y {X[j]:.0f}', ' '.join(f'{q} {M[q][j, i]:.2f}' for q in 'h t f r beam snow tree shrub herb moss gx gy'.split())); w[max(0, j - 40):j + 40, max(0, i - 40):i + 40] = 0
