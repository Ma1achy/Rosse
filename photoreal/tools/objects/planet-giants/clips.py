"""Two clips: Jupiter turning once, and two days of weather round the great spot. python3 clips.py turn|spot OUTDIR"""
import sys, numpy as np, giants as G, near as N
from light import *
from flow import unit, DAY, drift
which, out = sys.argv[1:3]; W = G.weather('jupiter'); e = G.exposure('jupiter'); t0 = W.t0 + W.window * DAY + W.dtf
if which == 'turn':
    n = 100; T = 9.925 * 3600                                  # one turn; the stored winds are in the turning frame
    for i in range(n): save(f'{out}/turn{i:03d}.png', film(glare(G.globe('jupiter', px=640, ss=1, lon=20 - 360 * i / n, lat=-4, phase=35, t=t0 + T * i / n)), e))
else:
    n = 72; v = W.F.vortices[0]
    for i in range(n):
        t = t0 + 1.9 * DAY * i / (n - 1); c = (v[0] + drift(W.F, [0], t)[0], v[1]); sun = unit(c[0] + 25, 0); p = N.patch('jupiter', *c, 48000, 27000, 50., sun, W, t); s = p['h'].shape; m = np.tile([0., 0., 1.], (s[0] * s[1], 1)); se = np.array([.42, .1, .9]); se /= np.linalg.norm(se)
        L = G.shade('jupiter', m, se, p['c'].ravel(), p['d'].ravel()) * p['lit'].ravel()[:, None]; save(f'{out}/spot{i:03d}.png', film(glare(G.rgb(L).reshape(*s, 3)), e))
