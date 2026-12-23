"""Whole giants from space: stored weather (trace.py) over solved columns of air (columns.py).
APPROXIMATE: cloud tops are a height field used for slope light; columns do not exchange light sideways."""
import os, sys
import numpy as np
from dataclasses import dataclass, field
from scipy.ndimage import map_coordinates
import columns as C, presets_flow as PF, trace as TR
from light import *
from optics import to_xyz, xyz_to_rgb, sun_irradiance
from flow import DAY, unit, drift

# latitude (planetographic), cloud 0-1, dye 0-1, strength of eddies below the grid
JUP = [[-90, .30, .30, .5], [-80, .28, .34, .4], [-74, .42, .26, .6], [-68, .36, .40, .7], [-63, .56, .24, .7], [-58, .36, .46, .8], [-53, .42, .44, .8], [-49, .62, .24, .8], [-44, .62, .30, .6], [-40, .48, .46, .6], [-36.5, .70, .22, .5], [-33, .52, .42, .5], [-30, .56, .38, .5], [-27, .82, .12, .3], [-21.5, .92, .06, .3], [-19.6, .22, .86, .8], [-16.5, .30, .74, 1], [-14, .52, .46, 1], [-11.5, .28, .80, .9], [-8.5, .14, .95, .5], [-6.6, .55, .45, .3], [-5, .88, .13, .2],
       [-2, .84, .22, .15], [-.4, .74, .30, .15], [1, .82, .20, .15], [5, .84, .14, .25], [7., .6, .3, .4], [8.6, .13, .95, .5], [12, .10, 1.1, .9], [15.5, .2, .9, .7], [17.4, .8, .12, .3], [21.5, .93, .05, .2], [23.2, .42, .72, .2], [25, .34, .74, .35], [27.5, .62, .32, .4], [31.5, .78, .16, .4], [35, .5, .46, .5], [38.5, .46, .44, .5], [42, .64, .24, .5], [47, .36, .48, .7], [51.5, .56, .28, .8], [57, .34, .48, .8], [62, .52, .28, .7], [67, .36, .42, .7], [73, .42, .28, .6], [80, .28, .36, .4], [90, .30, .32, .5]]
SAT = [[-90, .4, .5, .4], [-78, .5, .55, .3], [-70, .6, .5, .3], [-62, .5, .55, .3], [-55, .66, .45, .3], [-48, .5, .6, .3], [-42, .66, .5, .3], [-35, .52, .62, .3], [-28, .7, .55, .2], [-20, .6, .75, .15], [-12, .78, .5, .1], [-4, .92, .30, .05], [0, .95, .26, .05], [4, .92, .30, .05], [12, .78, .5, .1], [20, .62, .75, .15], [28, .7, .55, .2], [34, .5, .66, .3], [41, .66, .5, .3], [47, .48, .62, .3], [54, .66, .46, .3], [61, .5, .58, .3], [67, .58, .5, .3], [73.5, .46, .52, .2], [76, .62, .4, .15], [78.5, .36, .62, .2], [84, .4, .6, .3], [88.7, .2, .75, .2], [90, .2, .8, .1]]
NEP = [[-90, .10, .2, .3], [-72, .06, .30, .3], [-60, .0, .45, .3], [-48, .10, .34, .3], [-38, .12, .2, .3], [-25, .04, .22, .3], [-8, .0, .12, .2], [8, .0, .16, .2], [27, .10, .2, .3], [45, .03, .34, .3], [70, .03, .25, .3], [90, .05, .2, .3]]
URA = [[-90, .0, .62, .2], [-45, .0, .55, .2], [-15, .0, .42, .2], [0, .0, .30, .2], [20, .0, .38, .2], [38, .02, .34, .2], [45, .05, .12, .2], [60, .09, .04, .2], [80, .11, .0, .2], [90, .10, .02, .2]]

@dataclass
class Giant:
    kind: str; flat: float; table: list; au: float; distance: float = 14.           # eye distance in radii (sets star counts)
    waves: list = field(default_factory=list); wave_clear: list = field(default_factory=list); eddies: list = None; memory: tuple = (3., 1.); window: float = 7.
    relief: float = 26.                                                            # km from belt to zone
GIANTS = dict(
    jupiter=Giant('jupiter', .0649, JUP, 5.2, waves=[[np.radians(7.4), np.radians(2.1), 1.5e8, 10., 103 / 7e7]], wave_clear=[1.], eddies=[(1.1e6, 11., 1.), (5e5, 7., .5), (2.3e5, 4., .25)]),
    saturn=Giant('saturn', .098, SAT, 9.58, waves=[[np.radians(76.), np.radians(3.2), 1.15e8, 6., 0.]], wave_clear=[0.], eddies=[(9e5, 5., 1.), (4e5, 3., .5)], relief=30.),
    neptune=Giant('neptune', .0171, NEP, 30.1, eddies=[(1.4e6, 22., .8), (6e5, 12., .4)], memory=(3., .8), window=5., relief=14.),
    uranus=Giant('uranus', .0229, URA, 19.2, eddies=[(1.4e6, 9., 1.5), (6e5, 5., .7)], memory=(4., 1.), window=5., relief=20.))
_W = {}
def weather(kind, **kw):
    k = (kind, str(kw))
    if k not in _W: g = GIANTS[kind]; F = getattr(PF, kind)(**kw); _W[k] = TR.Weather(F, g.table, g.waves, g.wave_clear, g.eddies, g.memory, g.window)
    return _W[k]
def smooth(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

ANG = []
def inside(P, F, t):
    """Elliptic radius from each listed vortex at time t, one row per vortex."""
    out = []; D = drift(F, range(len(F.vortices)), t); ANG.clear()
    for (lo, la, a, st, v, sh), d in zip(F.vortices, D):
        c = unit(lo + d, la); cc = max(np.hypot(c[0], c[1]), 1e-6); m = P @ c; e = (-c[1] * P[:, 0] + c[0] * P[:, 1]) / cc; n = (P[:, 2] - m * c[2]) / cc; ANG.append(np.arctan2(n, e) if abs(la) > 80 or a > 4e6 else 0.); out.append(np.where(m > .2, np.sqrt((e / st)**2 + n * n) * F.R / a, 99.))
    return out

def paint(kind, P, W, t, px_km, part=1500000):
    """In parts, to hold memory down. Returns cloud, dye, height, a few extras, and per-vortex radii (only for small calls)."""
    if len(P) <= part: return _paint(kind, P, W, t, px_km)
    Q = [_paint(kind, P[a:a + part], W, t, px_km) for a in range(0, len(P), part)]; f = lambda i: np.concatenate([np.asarray(q[i], np.float32) for q in Q])
    return f(0), f(1), f(2), dict(open=np.concatenate([np.asarray(q[3]['open'], np.float32) for q in Q]), n=[np.concatenate([q[3]['n'][i] for q in Q]) for i in range(3)]), ([np.concatenate([np.asarray(np.min(q[4], 0), np.float32) for q in Q])] if len(Q[0][4]) else [])
def _paint(kind, P, W, t, px_km):
    """Cloud depth axis (0-1), dye axis (0 up) and cloud-top height (km) for points P."""
    o = W(P, t, px_km); n1, n2, n3 = o['n']; la = np.degrees(np.arcsin(np.clip(P[:, 2], -1, 1))); g = GIANTS[kind]; r = inside(P, W.F, W.t1 if t is None else t)
    o['ang'] = ANG
    if kind == 'jupiter':
        po = smooth(abs(la), 42, 60); rough = np.interp(la, [r_[0] for r_ in g.table], [r_[3] for r_ in g.table]); a = .35 + .65 * rough; turn = o['turn'] * np.where(abs(la) > 78, .6, 1.)
        c = o['cloud'] + (a + .5 * po) * (.13 * n1 + .11 * n2 + .03 * n3) + (.8 + .9 * po) * turn + 2. * o['fresh'] - .35 * o['clear']; d = o['dye'] * (1 + a * (.24 * n1 - .2 * n2)) - .6 * turn - 2.2 * o['fresh'] - .3 * o['clear']; d = np.maximum(d, .02) * 2.35
        for k, v in enumerate(W.F.vortices):
            if abs(v[1]) > 80:                                      # polar cyclones: a clear eye and cloud arms wound the way the wind turns
                x = r[k]; b = o['ang'][k]; arm = np.sin(3 * b + np.sign(v[1]) * 5.5 * np.log(np.maximum(x, .05)) + .7 * n1); q = np.exp(-(x / 1.45)**4); c += q * (.30 * arm * smooth(x, .1, .4) + .16) - .5 * np.exp(-(x / .16)**2); d *= 1 - .45 * q; continue
            x = r[k] * (1 + .02 * n1.clip(-2, 2)); core = np.exp(-(x / 1.02)**6)
            if v[2] > 4e6: ring = np.exp(-((x - 1.32) / .2)**2); c = c * (1 - .7 * ring) + .9 * .7 * ring; d *= 1 - .8 * ring; c = c * (1 - core) + core * (.92 + .06 * n2); d = d * (1 - core) + core * np.maximum(4.9 + .8 * np.sin(2 * ANG[k] + 5. * np.log(np.maximum(x, .08)) + .8 * n1) * smooth(x, .1, .4) + .7 * n1 + .55 * n2 + .3 * n3 - .9 * np.exp(-((x - .55) / .22)**2) + .5 * np.exp(-(x / .25)**2), .8)
            elif v[2] > 2.4e6: c = c * (1 - core) + core * .9; d = d * (1 - core) + core * (.35 + 1.1 * np.exp(-((x - .55) / .22)**2) + .1 * n2)
            elif v[4] > 0: c = c * (1 - .9 * core) + .9 * core * (.95 + .04 * n2); d *= 1 - .85 * core
            else: c = c * (1 - core) + core * (.08 + .03 * n2); d = d * (1 - core) + core * (3.0 + .3 * n2)
        h = g.relief * c + 14 * np.clip(o['fresh'] * 6, 0, 1)
    elif kind == 'saturn':
        c = o['cloud'] + .035 * n1 + .03 * n2 + .02 * n3 + .9 * o['turn'] + 1.4 * o['fresh']; d = np.maximum(o['dye'] * (1 + .05 * n1 + .04 * n2) - .4 * o['turn'] - .6 * o['fresh'], .02) * 3.2
        for k, v in enumerate(W.F.vortices):
            core = np.exp(-r[k]**4)
            if abs(v[1]) > 80: c -= .25 * core; d += 1.2 * core
            else: c += .22 * core; d -= .6 * core
        h = g.relief * c
    else:
        band = o['cloud']; nep = kind == 'neptune'; streak = smooth(.62 * n1 + .62 * n2 + .22 * n3 + 9 * o['turn'], *((.45, 3.1) if nep else (1.9, 3.6))); c = (.05 if nep else 1.5) * band * (1 + (.3 if nep else .06) * n1) + streak * band * (8. if nep else 1.6) + (3. * o['fresh'] if nep else .7 * o['fresh']) * smooth(n2, -.6, 1.4)
        d = o['dye'] + (.05 * n1 + .03 * n2) * (1 if nep else .5) - .8 * o['turn']
        for k, v in enumerate(W.F.vortices):
            if v[2] > 2.5e6: core = np.exp(-(r[k] / .95)**6); d = d * (1 - core) + core * (.98 + .05 * n2); c *= 1 - core; south = smooth(-(la - v[1]) * np.radians(1) * W.F.R / v[2], .15, .9); c += np.exp(-((r[k] - 1.18) / .16)**2) * south * smooth(n2 + .4 * n3, -.5, 1.3) * .8
            else: c += .7 * np.exp(-(r[k] / .55)**4) * smooth(n2, -1.2, .8); d += .25 * np.exp(-r[k]**4)
        h = g.relief * c; d = np.clip(d, 0, 1) * 5.5
    o['open'] = .55 * smooth(abs(la), 62, 80) * smooth(.75 - c, .1, .7) + .58 * smooth(o['clear'] * (1 + .3 * n1 + .3 * n2), .03, .42) * (1 - smooth(o['fresh'], .02, .1)) if kind == 'jupiter' else 0 * c
    return c, d, h, o, r

def n_(o): return o['n'][1]
def camera(lon, lat, roll=0.):
    f = unit(lon, lat); r = np.cross([0, 0, 1.], f); r /= np.linalg.norm(r); u = np.cross(f, r); c, s = np.cos(roll), np.sin(roll); return np.stack([c * r + s * u, -s * r + c * u, f])
def star_dir(phase, tilt=0.):
    a, t = np.radians(phase), np.radians(tilt); return np.array([np.sin(a) * np.cos(t), np.sin(a) * np.sin(t), np.cos(a)])
WHITE = None
def rgb(L):
    """Spectral radiance on columns.LAM to linear screen colours, sunlight = white, luminance in cd/m2."""
    w = xyz_to_rgb(to_xyz(sun_irradiance(C.LAM), C.LAM)); return xyz_to_rgb(to_xyz(L, C.LAM)) * ((w @ LUM) / w)

_T = {}
def shade(kind, N, s, c, d):
    """Colour of each point: normals N in eye axes, star s, cloud axis c, dye d."""
    key = (kind, tuple(np.round(s, 5)))
    if key not in _T: _T[key] = np.log(np.maximum(C.disc_table(kind, s), 1e-12))
    T = _T[key]; _, D, Y = C.MAKE[kind]; n = T.shape[2]
    qc = np.clip(np.interp(np.clip(c, 0, 1) * np.log(30.), np.log(np.array(D) / D[0]), np.arange(len(D))), 0, len(D) - 1) if D[0] > 0 else np.interp(np.clip(c, 0, 1) * D[-1], D, np.arange(len(D)))
    qd = np.interp(d, Y, np.arange(len(Y))); i = np.minimum(qc.astype(int), len(D) - 2); j = np.minimum(qd.astype(int), len(Y) - 2); fi, fj = qc - i, qd - j
    x, y = (N[:, 0] + 1) / 2 * (n - 1), (N[:, 1] + 1) / 2 * (n - 1); xi, yi = np.minimum(x.astype(int), n - 2), np.minimum(y.astype(int), n - 2); fx, fy = x - xi, y - yi; L = 0
    for a, wa in ((0, 1 - fi), (1, fi)):
        for b, wb in ((0, 1 - fj), (1, fj)):
            for e, we in ((0, 1 - fy), (1, fy)):
                for f, wf in ((0, 1 - fx), (1, fx)): L = L + (wa * wb * we * wf)[:, None] * T[i + a, j + b, yi + e, xi + f]
    return np.exp(L) * C.soft(N @ s)[:, None]

def globe(kind='jupiter', px=1000, lon=0., lat=0., phase=20., tilt=8., t=None, half=1.08, ss=2, center=(0., 0.), roll=0., moons=(), rings=None, W=None, star_seed=3, parts=False):
    g = GIANTS[kind]; W = W or weather(kind); n = px * ss; R = W.F.R; a = (np.arange(n) + .5) / n * 2 * half - half; u, v = np.meshgrid(a + center[0], -a + center[1]); u = u.astype(np.float64); Cm = camera(lon, lat, roll); s = star_dir(phase, tilt); spx = 2 * half / n; km = spx * R / 1e3
    pole = Cm @ np.array([0, 0, 1.]); q = 1 / (1 - g.flat)**2 - 1; op = u * pole[0] + v * pole[1]; A = 1 + q * pole[2]**2; b = q * op * pole[2]; cc = u * u + v * v + q * op * op - 1; dd = b * b - A * cc; on = dd > 0; z = (-b + np.sqrt(np.maximum(dd, 0))) / A
    X = np.stack([u, v, z], -1)[on]; N = X + q * (X @ pole)[:, None] * pole; N /= np.linalg.norm(N, axis=1, keepdims=True); P = np.ascontiguousarray(N @ Cm)
    c, d, h, o, r = paint(kind, P, W, t, km); mu0 = N @ s
    # slope light: the height field tilts the local ground against the star
    H = np.zeros((n, n)); H[on] = h; gy, gx = np.gradient(H, km); sl = gx[on] * s[0] - gy[on] * s[1]; edge = N[:, 2] > .12
    lit = np.where(edge & (mu0 > 0), np.clip(1 - sl / np.maximum(mu0, .03), .3, 1.8), 1.)
    L = shade(kind, N, s, c, d)
    if kind == 'jupiter': L = L * (1 - o['open'][:, None]) + shade('clearing', N, s, 0 * c, np.clip(.8 + .2 * n_(o), 0, 1)) * o['open'][:, None]
    L = L * lit[:, None]
    for (mx, my, mz, mr, al) in moons:                          # shadow of a moon: umbra and penumbra from the star's true size
        m = np.array([mx, my, mz]); w = m - X; al_ = w @ s; dist = np.linalg.norm(w - al_[:, None] * s, axis=1); pen = al_ * .00465 / g.au; L *= np.where(al_ > 0, 1 - np.clip((mr + pen - dist) / np.maximum(2 * np.minimum(pen, mr), 1e-6), 0, 1), 1.)[:, None]
    if rings is not None: L = rings.shade_planet(L, X, N, s, Cm, C.LAM)
    out = np.zeros((n, n, 3)); out[on] = rgb(L); zz = np.where(on, z, -9.)
    if rings is not None: out = rings.draw(out, u, v, zz, s, Cm, g, rgb, spx * ss)
    for (mx, my, mz, mr, al) in moons:
        r2 = ((u - mx)**2 + (v - my)**2) / mr**2; k = (r2 < 1) & (mz > zz); w = np.sqrt(1 - r2[k]); m0 = np.maximum((u[k] - mx) / mr * s[0] + (v[k] - my) / mr * s[1] + w * s[2], 0); out[k] = rgb(sun_irradiance(C.LAM) / g.au**2 / np.pi * np.array(al))[None] * (m0 / (m0 + w + 1e-3) * 2)[:, None]        # rough airless ground (Lommel-Seeliger)
    img = out.reshape(px, ss, px, ss, 3).mean((1, 3)); cover = (on if rings is None else on | (rings.cover(u, v, Cm) > .3)).reshape(px, ss, px, ss).mean((1, 3)); img += stars(px, px, spx * ss / g.distance, star_seed) * (1 - cover)[..., None]
    return (img, dict(c=c, d=d, h=h, o=o, on=on, P=P, N=N, L=L)) if parts else img
def exposure(kind, level=.50): return level / (133000 / GIANTS[kind].au**2 * .62 / np.pi)
