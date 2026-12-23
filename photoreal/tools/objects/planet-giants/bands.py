"""The same weather in other light, and the night side. python3 bands.py bands|night|greatstorm OUT PX
APPROXIMATE: each band is a one-line radiative rule on cloud depth, dye and height; levels are PRIOR."""
import sys
import numpy as np, giants as G, columns as C, presets_flow as PF, trace as TR
from light import *
from flow import unit, DAY
from weather import fbm, noise
from numba import njit, prange

def disc(px, lon, lat, phase, kind='jupiter', half=1.08, W=None, roll=0.):
    g = G.GIANTS[kind]; W = W or G.weather(kind); a = (np.arange(px) + .5) / px * 2 * half - half; u, v = np.meshgrid(a, -a); Cm = G.camera(lon, lat, roll); s = G.star_dir(phase, 8.); pole = Cm @ np.array([0, 0, 1.]); q = 1 / (1 - g.flat)**2 - 1; op = u * pole[0] + v * pole[1]; A = 1 + q * pole[2]**2; b = q * op * pole[2]; D = b * b - A * (u * u + v * v + q * op * op - 1); on = D > 0; z = (-b + np.sqrt(np.maximum(D, 0))) / A
    X = np.stack([u, v, z], -1)[on]; N = X + q * (X @ pole)[:, None] * pole; N /= np.linalg.norm(N, axis=1, keepdims=True); P = np.ascontiguousarray(N @ Cm); return u, v, on, X, N, P, s, W, G.paint(kind, P, W, None, 2 * half / px * W.F.R / 1e3)
def oval(P, north=True):
    """Distance (deg) from the main auroral oval: centred off the pole as the tilted field sets it (PRIOR)."""
    c = unit(180, 74) if north else unit(20, -83); d = np.degrees(np.arccos(np.clip(P @ c, -1, 1))); e = P - (P @ c)[:, None] * c; w = np.arctan2(e @ np.cross(c, [0, 0, 1.]), e @ np.array([0, 0, 1.])); return d - (13.5 if north else 11.) - 1.6 * np.cos(2 * w), w
def aurora(P, mu, t=0.):
    g = 0
    for nth in (True, False):
        d, w = oval(P, nth); ph = _n(np.stack([np.cos(w), np.sin(w), 0 * w + t], -1) * 3., 5); fine = _n(np.stack([np.cos(w) * 40, np.sin(w) * 40, d * .6], -1), 9); g = g + np.exp(-(d / (.45 + .25 * np.clip(ph, 0, 2)))**2) * (1 + .7 * ph + .35 * fine).clip(.15) + .25 * np.exp(-np.maximum(-d, 0) / 5.) * (d < 0) * (1 + .35 * _n(P * 26., 7)).clip(0)
    return g / np.maximum(mu, .16)                                       # a thin shell brightens toward the edge
@njit(parallel=True, cache=True)
def _n(X, seed):
    o = np.empty(X.shape[0])
    for i in prange(X.shape[0]): o[i] = fbm(X[i, 0], X[i, 1], X[i, 2], seed, 4, .55)
    return o
def bands(px):
    u, v, on, X, N, P, s, W, (c, d, h, o, r) = disc(px, -60, 0, 8.); mu, mu0 = N[:, 2], np.maximum(N @ s, 0); la = np.abs(np.degrees(np.arcsin(P[:, 2]))); c = np.clip(c, 0, 1.1); red = np.min([r[0]], 0); hi = np.exp(-(red / 1.05)**4); k = mu0**.95 * mu**-.05; out = {}; op = o['open']; hood = G.smooth(la, 58, 74)
    out['uv'] = (.30 - .035 * np.minimum(d, 4) - .13 * hood) * np.sqrt(np.maximum(mu0, 0)) * 1.6 + .30 * np.clip(aurora(P, mu) * .4, 0, 1.6)     # 0.16-0.30 um: air bright, dye and polar haze dark, hydrogen aurora
    vis = np.zeros((px, px, 3)); vis[on] = G.rgb(G.shade('jupiter', N, s, c, d)); out['visible'] = vis
    top = .10 + .42 * np.clip(h / 26, 0, 1.2)**2 + .5 * hi + .35 * np.exp(-(la / 6.5)**2) + .55 * hood; out['methane'] = top * mu0 * np.exp(-.55 * (1 / np.maximum(mu, .05) + 1 / np.maximum(mu0, .05) - 2) * .35)      # 0.889 um: only high cloud shines
    out['five'] = np.exp(-4.6 * np.clip(c + .12, 0, 1.2)) * (1 - op) + op * 1.0; out['five'] *= mu**.7 * (1 - .75 * hood * 0 - hi)      # 5 um: heat from 4-6 bar through gaps in the cloud
    Tb = 142 + 26 * np.clip(1 - c, 0, 1)**1.2 + 18 * op - 9 * np.exp(-(la / 6)**2) + 5 * np.log(np.maximum(mu, .05)); out['radio'] = np.clip((Tb - 122) / 68, 0, 1)       # 2-6 cm: warm where ammonia has rained out
    full = []; f = lambda a: (lambda z: (z.__setitem__(on, a), z)[1])(np.zeros((px, px)))
    for n in ('uv', 'visible', 'methane', 'five', 'radio'): full.append(out[n] if n == 'visible' else np.repeat(f(out[n])[..., None], 3, 2))
    # below 1.5 GHz the light comes from trapped electrons, not the planet
    u, v = u * 2.6, v * 2.6; tm = np.radians(9.6); m = u * np.sin(tm) + v * np.cos(tm); q = u * np.cos(tm) - v * np.sin(tm); sy = (.55 + .45 * np.exp(-((np.abs(q) - 1.4) / .4)**2)) * np.exp(-np.maximum(np.abs(q) - 1.45, 0)**2 / .30) * np.exp(-(m / .17)**2) * ((np.abs(q) > 1) | (u * u + v * v > 1) | (m < .05)) + .34 * np.exp(-((np.abs(q) - 1.25) / .22)**2 - ((np.abs(m) - .62) / .15)**2); full.append(np.repeat((sy + .16 * (u * u + v * v < 1))[..., None], 3, 2)); return full
def night(px):
    """Night side with aurora and one long exposure of lightning; the eye is inside the planet's shadow."""
    u, v, on, X, N, P, s, W, (c, d, h, o, r) = disc(px, 200, 38, 179.9, half=1.10); mu = N[:, 2]; L = np.zeros((len(P), 3)); A = aurora(P, mu); out = np.zeros((px, px, 3)); ray = 1e10 * 6.626e-34 * 3e8 / (4 * np.pi)
    ha = 45e3 * ray / 656e-9 * 683 * .066; hb = 12e3 * ray / 486e-9 * 683 * .20; L = L + A[:, None] * (np.array([.95, .16, .34]) / .33 * ha + np.array([.25, .45, 1.]) / .45 * hb)
    g = np.random.default_rng(4); la = np.concatenate([g.normal(46, 5, 420), g.normal(-48, 6, 260), g.normal(13, 3, 90), g.normal(-16, 3, 70)]); lo = g.uniform(0, 360, la.size); cl = g.uniform(0, 360, 60); lo = np.where(g.random(la.size) < .8, cl[g.integers(0, 60, la.size)] + g.normal(0, 1.6, la.size), lo); F = unit(lo, la).T; Cm = G.camera(200, 38); E = 10**g.normal(8.6, .7, la.size); sc = px / 2 / 1.10; fl = np.zeros((px, px)); km2 = (W.F.R / sc)**2
    for f, e in zip(F, E):                                               # each flash spreads through cloud to a glow about 60 km across
        q = Cm @ f
        if q[2] < .1 or False: continue
        i, j = (q[0] + 1.10) * sc - .5, (1.10 - q[1]) * sc - .5; a, b = int(i), int(j); y, x = np.mgrid[max(b - 9, 0):b + 10, max(a - 9, 0):a + 10]; R_ = max(6e4 / W.F.R * sc, .6); k = np.exp(-((x - i)**2 + ((y - j))**2) / (2 * R_**2)); fl[y, x] += e / 15. * k / k.sum() * 100 / km2 / np.pi            # light over a 15 s exposure
    out[on] = L; out += fl[..., None] * np.array([.8, .95, 1.35]); return out + stars(px, px, 2.2 / px / 5., 8) * (~on)[..., None]
def greatstorm(px):
    """A storm that wraps the planet: one plume fed at 35 N for weeks, its cloud carried round by the winds."""
    F = PF.saturn(512, spinup=24., keep=8., wakes=[[60., 1.6, 34.5, 1.5, 46.]]); F.name = 'saturnstorm'; g = G.GIANTS['saturn']; W = TR.Weather(F, g.table, g.waves, g.wave_clear, g.eddies, (3., 9.), 7.6); B = W.run['births']; b = abs(B[:, 2] - 34.5) < 1.6; W.src[:, 0] *= 16.; 
    import rings; return G.globe('saturn', px=px, ss=2, lon=95, lat=30, phase=20, tilt=14, half=1.45, W=W, rings=rings.Rings())
if __name__ == '__main__':
    w, out, px = sys.argv[1], sys.argv[2], int(sys.argv[3])
    if w == 'bands':
        I = bands(px); e = G.exposure('jupiter'); R_ = [film(glare(a), e if i == 1 else (.85, 1, .85, 1.0, .8, .8)[i]) for i, a in enumerate(I)]; save(out, np.concatenate([np.concatenate(R_[:3], 1), np.concatenate(R_[3:], 1)]))
    elif w == 'night': X = night(px); np.save(out + '.npy', X.astype('f4')); print(np.percentile(X @ LUM, [50, 90, 99, 99.9])); save(out, film(glare(X), .45 / np.percentile(X @ LUM, 99.3)))
    else: X = greatstorm(px); np.save(out + '.npy', X.astype('f4')); save(out, film(glare(X), G.exposure('saturn')))
