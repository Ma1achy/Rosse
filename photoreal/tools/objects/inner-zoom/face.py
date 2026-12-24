"""A crystal face with steps: a screw of the lattice comes up through the rhomb face of quartz, and the face can only grow round it, one sheet a turn. face.py <out.png> [w h]"""
import math, sys
import numpy as np
import label
from scope import *; from quartz import warm, scale01, trace, RHOMB
def face(field_nm, W, H, seed=61):
    x, y = np.meshgrid((np.arange(W) + .5 - W / 2) * field_nm / W, (H / 2 - np.arange(H) - .5) * field_nm / W); px = field_nm / W; d = RHOMB / 10; turns = np.zeros_like(x)
    # speed of a step by its direction: slow along the crystal's own edges, so the turns are not round
    def dist(X, Y): return np.maximum.reduce([np.abs(X) * 1.0, np.abs(.5 * X + .866 * Y) * .92, np.abs(-.42 * X + .907 * Y) * .84]) * .55 + .45 * np.hypot(X, Y)
    best = np.full_like(x, -1e9)
    for k, (cx, cy, s, lead) in enumerate(((-120., 60., 1, 0.), (560., -330., -1, -5.6), (-760., -520., 1, -8.2))):
        X, Y = x - cx + 13 * fbm(x / 120, y / 120, seed + k, 3), y - cy + 13 * fbm(x / 120, y / 120, seed + 9 + k, 3); th = s * np.arctan2(Y, X) / (2 * math.pi); w = 74. * (1 + .22 * lattice_noise(np.hypot(X, Y) / 260, np.zeros_like(X), seed + 50 + k)); u = -dist(X, Y) / w + th; n = np.floor(u - lead * 0) - th + lead; best = np.maximum(best, n + th * 0 + 0)
        ramp = np.clip(1 - np.hypot(X, Y) / 9, 0, 1); best = np.where(np.hypot(X, Y) < 9, np.maximum(best, n), best)
    h = best * d; q = blur(h, .8 / px); e = np.hypot(*np.gradient(q, px)); h = h + .045 * fbm(x / 14, y / 14, seed + 20, 3)
    d1, d2, I, J, *_ = cells(x / 150, y / 150, seed + 30); r = d1 * 150; R = 4 + 9 * vhash(I, J, seed + 31); h = h + (vhash(I, J, seed + 32) < .30) * .75 * np.exp(-(r / R) ** 4)     # small things that lie about
    return blur(h, 2.4 / px)
def picture(field_nm, W, H): h = face(field_nm, W, H); px = field_nm / W; gy, gx = np.gradient(h, px); z = scale01(trace(h, .035, 3, 0) + .05 * np.cumsum(np.random.Generator(np.random.PCG64(4)).normal(0, .12, (H, 1)), 0) * .3); return np.clip(warm(z) * (1 + 2.6 * (-gx * .8 + gy * .6))[..., None], 0, 1)
if __name__ == '__main__': o = sys.argv[1]; W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1200, 800); label.label(picture(1900., W, H), 1900e-9, 'probe (AFM), height in false colour', 'rhomb face of quartz growing round screws in the lattice; each step one sheet, 0.33 nm').save(o)
