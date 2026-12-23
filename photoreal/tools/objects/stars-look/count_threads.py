"""What threads cost at the real frame size, counted: LOOK_COUNT=1 OMP_NUM_THREADS=1 python count_threads.py   (cheap setting: LOOK_Q=0.4)"""
import os
import scenes as Z
from scenes import *

TH.SHARE = .35 if float(os.environ.get('LOOK_Q', 1)) < 1 else 1.; W, H = 3024, 1890
def tally(): o = (ct.c_longlong * 6)(); LIB.tally(o); return np.array(o[:], float)
def show(name, c, v): tally(); TH.draw(c, v); t = tally(); px = W * H; print(f'{name:28s} {len(v):7d} threads  {v.shape[1]:4d} points  {t[4] / 1e6:7.2f} M dabs  {t[5] / px:7.1f} writes a pixel  {(t[4] * 80 + t[5] * 12) / px / 1e3:6.2f} thousand operations a pixel  {len(v) * v.shape[1] * 16 / 1e6:6.1f} MB of vertices', flush=True)
L = sun(); m, ax, s = region(L); v = TH.bundles(L, m, ax, s); fov = np.degrees(2 * np.arctan(1.6 * s / 1.2))
show('loops filling the view', limb_view(m, ax, 1.2, .0, fov, W, H, side=.5, aim=.4 * s, ss=1), v); show('same, five times farther', limb_view(m, ax, 1.2, .0, fov * 5, W, H, side=.5, aim=.4 * s, ss=1), v)
P = [p for p in L.star.at(L.t / 24)['pairs']]; e = unit(np.array([1, .2, .12])) * 7; V = [TH.bundles(L, unit(p.plus + p.minus), unit(np.cross(np.cross(unit(p.plus + p.minus), p.plus - p.minus), unit(p.plus + p.minus))), np.linalg.norm(p.plus - p.minus), n=70, seed=i) for i, p in enumerate(P[:8])]; show('whole star, all regions', Camera(e, fov=22, w=W, h=H, ss=1), np.concatenate(V))
q = unit(np.array([1, -.6, .62])); a = unit(np.cross([0, 0, 1], q)); c = limb_view(q, a, .45, .004, 9., W, H, aim=.0035, ss=1); show('spicules', c, TH.spicules(L, c))
F = sun(flare=[*m, L.t - .9, .75 * s, 1., 0, 0]); show('flare arcade', over_view(m, ax, 1.2, np.degrees(2 * np.arctan(1.5 * s / 1.2)), W, H, tilt=1.0, turn=.5, ss=1), TH.arcade(F))
R = rope(unit(np.array([.25, -1, .30])), (1, .30, .55), 5.6, n=64, width=.5, twist=1.1, mass=9e6, core=2.4, front=1.6); c = Camera(unit(np.array([1, .2, .12])) * 30, fov=26, w=W, h=H, ss=1); show('ejection core', c, TH.rope_threads(R, c.eye))
c = Camera((3.5, -23, 9.5), fov=32, w=W, h=H, ss=1); show('accretion streams', c, TH.funnels(tilt=.32, azimuth=-1.1, n=6000, rin=4.6)[0])
