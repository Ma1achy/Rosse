"""Frames of a dive to pictures, with a camera that adapts slowly: python3 clip.py DIR/NAME [wb] [ev]. Exposure and colour balance are measured in every
frame and smoothed over a third of a second, as an automatic camera does, so passing the surface does not flash."""
import sys, glob, numpy as np
from PIL import Image
import develop as D
n = sys.argv[1]; wb = float(sys.argv[2]) if len(sys.argv) > 2 else .6; ev = float(sys.argv[3]) if len(sys.argv) > 3 else .3; F = sorted(glob.glob(n + '-????.lin')); w = np.array([.2126, .7152, .0722]); cy, card = [], []
for f in F: L, c, px = D.load(f); Y = L @ w; cy.append(max(np.percentile(Y, 50) / .16, np.percentile(Y, 98) / 1.1)); card.append(c / (c @ w))
def slow(x, s=7.): x = np.asarray(x, 'f8'); i = np.arange(len(x)); k = np.exp(-.5 * ((i[:, None] - i[None]) / s)**2); return (k @ x) / (k.sum(1) if x.ndim == 1 else k.sum(1)[:, None])
cy, card = np.exp(slow(np.log(cy))), slow(np.array(card)); r = np.random.default_rng(0)
for q, f in enumerate(F): L, _, px = D.load(f); im = D.develop(L, (card[q] * cy[q]).astype('f4'), px, ev, wb, fixed={'cy': cy[q]}); Image.fromarray(np.clip(im * 255 + r.random(im.shape), 0, 255).astype('u1')).save(f[:-4] + '.png')
