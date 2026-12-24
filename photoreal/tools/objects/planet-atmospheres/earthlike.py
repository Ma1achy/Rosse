"""Weather maps of an Earth-like world at any moment: cloud depth, top height, ice share, rain. Uses weather.py.
Climatological cover against latitude is PRIOR; the fronts, comma clouds and dry slots are not drawn, they follow from tracing."""
import numpy as np
from numba import njit, prange
from weather import *

R = 6.371e6
JET = np.array([[-90, -2], [-72, -4], [-62, 4], [-48, 22], [-38, 16], [-29, 2], [-18, -7], [-8, -6], [0, -4], [8, -6], [18, -7], [29, 2], [38, 15], [47, 19], [62, 4], [72, -4], [90, -2]], float)
COVER = np.array([[0, .50], [5, .58], [9, .45], [15, .28], [22, .22], [30, .34], [38, .50], [47, .62], [58, .72], [68, .66], [80, .55], [90, .5]], float)

def storms(t, seed):
    """Weather systems alive at t: births hashed by slot, so any date can be asked for directly."""
    V, D, info = [], [], []
    for hemi in (1, -1):
        for lane in range(8):                                   # temperate lows, one per lane, life six days
            life = 6.5 * DAY; g = t / life + lane / 8 + .37 * (hemi < 0); k = int(np.floor(g)); a = (g - k) * life; r = np.random.default_rng([seed, lane, hemi + 5, k + 100000])
            lat0, lon0 = hemi * r.uniform(38, 53), 45 * lane + r.uniform(-16, 16); u, v = r.uniform(7, 13), r.uniform(1.0, 2.6)
            lat = lat0 + hemi * np.degrees(v * a / R); lon = lon0 + np.degrees(u * a / (R * np.cos(np.radians(lat)))); grow = np.clip(a / (1.6 * DAY), 0, 1) * np.clip((life - a) / (1.3 * DAY), 0, 1)
            V.append([*unit(lon, lat), r.uniform(4.5e5, 8.5e5) / R, hemi * r.uniform(19, 29) * grow, .9, 1.]); D.append([u / (R * np.cos(np.radians(lat))), hemi * v / R * np.cos(np.radians(lat)), a - 1.6 * DAY, 1.6 * DAY]); info.append((1, grow, a))
        for lane in range(4):                                   # subtropical highs, slow and long-lived
            r = np.random.default_rng([seed, lane, hemi + 25]); V.append([*unit(90 * lane + r.uniform(-20, 20) + 8 * np.sin(t / (9 * DAY) + lane), hemi * r.uniform(27, 34)), 1.5e6 / R, -hemi * 9., 1.2, 1.4]); D.append([0, 0, 1e9, 1.]); info.append((0, 1, 0))
        for lane in range(3):                                   # hurricanes: rare, warm water only
            life = 11 * DAY; g = t / life + lane / 3 + .21 * (hemi < 0); k = int(np.floor(g)); a = (g - k) * life; r = np.random.default_rng([seed, lane, hemi + 45, k + 100000])
            if r.random() > (.75 if hemi > 0 else .3): continue
            lat = 11 + np.degrees(1.9 * a / R) + 9 * (a / life)**2; lon = r.uniform(0, 360) - np.degrees((5.5 - 9 * (a / life)**2) * a / R); grow = np.clip(a / (3 * DAY), 0, 1) * np.clip((life - a) / (2 * DAY), 0, 1)
            V.append([*unit(lon, hemi * lat), 4.5e4 * r.uniform(.7, 1.4) / R, hemi * 58 * grow, .62, 1.]); D.append([-5.5 / R / np.cos(np.radians(lat)), hemi * 1.9 / R, a - 3 * DAY, 3 * DAY]); info.append((2, grow, a))
    return np.array(V), np.array(D), np.array(info, float)

@njit(cache=True, fastmath=True)
def _s(a, b, x):
    x = min(max((x - a) / (b - a), 0.), 1.); return x * x * (3 - 2 * x)

@njit(parallel=True, cache=True, fastmath=True)
def _clouds(P, X, w, idx, X0, V, info, cover, land, seed, px_km, spins):
    """P now; X[n, group, generation, 3] noise origins; X0 origin over the fixed window. -> tau, top km, cirrus tau, rain."""
    n = P.shape[0]; out = np.zeros((n, 4), np.float32)
    for q in prange(n):
        p = P[q]; g = np.zeros(4); oct_ = (2, 2, 2, max(1, int(np.log2(max(36. / px_km, 1.)) + 1.5)))
        F = (R / 2.4e6, R / 6.5e5, R / 1.7e5, R / 4.2e4)
        for k in range(4):
            for h in range(2):
                f = F[k]; g[k] += w[k, h] * fbm(X[q, k, h, 0] * f, X[q, k, h, 1] * f, X[q, k, h, 2] * f, seed + 1000 * k + 50021 * int(idx[k, h]), oct_[k], .55)
        lat = np.degrees(np.arcsin(p[2])); la0 = np.degrees(np.arcsin(min(max(X0[q, 2], -1.), 1.))); al = abs(la0); g2 = .8 * g[2] + .6 * g[3]; cyc = 0.; hur = 0.; htau = 0.; hmask = 0.; wound = 0.
        for v in range(V.shape[0]):
            c = p[0] * V[v, 0] + p[1] * V[v, 1] + p[2] * V[v, 2]
            if c < .85: continue
            d = np.arccos(min(c, 1.)) / V[v, 3]
            if info[v, 0] == 1: cyc += info[v, 1] * np.exp(-(d / 2.6)**2)
            elif info[v, 0] == 2 and d < 22:
                # angle about the storm in a frame wound into a log spiral
                cc = max(np.sqrt(V[v, 0]**2 + V[v, 1]**2), 1e-6); e = (-V[v, 1] * p[0] + V[v, 0] * p[1]) / cc; m = (p[2] - c * V[v, 2]) / cc; th = np.arctan2(m, e) * np.sign(V[v, 2])
                arm = np.cos(2 * th + 5.2 * np.log(d + .3) + 1.1 * g[1]) ; arm = .5 + .5 * arm + .45 * g2 * min(d / 4, 1.)
                wall = np.exp(-((d - 1.15) / .42)**2) if d < 1.15 else np.exp(-(d - 1.15) / 2.4)
                shield = 1 - _s(4.5, 10.5, d * (1 + .13 * g[1] + .05 * g2)); band = _s(.35, .95, arm) * (1 - _s(9., 19., d))
                eye = _s(.42, .72, d + .04 * g2); a = info[v, 1]
                htau += a * eye * (75 * wall + 16 * shield * (.6 + .5 * arm) + 26 * band * np.exp(-d / 9)); hmask = max(hmask, a * (1 - _s(8., 17., d)))
        i = 0
        while i < cover.shape[0] - 2 and cover[i + 1, 0] < al: i += 1
        f = min(max((al - cover[i, 0]) / (cover[i + 1, 0] - cover[i, 0]), 0.), 1.); C = cover[i, 1] * (1 - f) + cover[i + 1, 1] * f
        cyc = min(cyc, 1.); equ = np.exp(-((lat - 6. - 2.5 * g[0]) / 5.)**2); sub = _s(13., 20., abs(lat)) * (1 - _s(30., 38., abs(lat)))
        # polar air drawn toward the equator is dry aloft and breaks into open cells; the front rides its edge
        cold = _s(1., 7., al - abs(lat)) * _s(30., 38., al); fr = np.exp(-((al - 43. + 1.3 * g[1]) / 2.6)**2) + .55 * np.exp(-((al - 49. + 1.2 * g[1]) / 1.8)**2); fr = min(fr, 1.) * (.12 + 1.05 * cyc)
        C = C * (1 - .55 * cold) + .5 * fr
        G = (.6 * g[0] + .6 * g[1] + .53 * g2); z = gauss_cut(min(max(C, .02), .97)); d = G - z
        base = 2.6 * (np.exp(1.5 * min(max(d, 0.), 2.6)) - 1) * _s(0., .25, d)
        # stratocumulus sheets off the dry coasts: closed cells
        sc = sub * _s(-.1, .8, g[0] * .9 + .5 * (1 - land[q]) - .2) * (1 - land[q]); cell = abs(g2) * .9 + .25 * g[1]; sct = 9 * sc * _s(-.15, .75, .75 - cell)
        # popcorn: open cells in cold air, trade cumulus, afternoon cumulus on land
        pc = (cold * .8 + .35 * sub + .3 * equ); pop = 11 * pc * _s(.75, 1.7, g2 + .35 * g[1] - .1)
        deep = equ * _s(-.1, 1.2, .45 * g[0] + .85 * g[1] + .3 * g2); tdeep = 48 * deep * _s(-.9, 1., g2)
        tf = 26 * fr * _s(-1.3, .8, .4 * g[1] + .7 * g2 + .4); lowt = base * (1 - .5 * equ) + sct + pop; dry = 1 - .85 * hmask
        tau = (lowt + tdeep + tf) * dry + htau
        top = (lowt * (1.6 + 1.5 * min(max(d, 0.), 1.5)) + tdeep * 13. + tf * 7.5) * dry + htau * 14.; top = top / tau if tau > .01 else 1.5
        # cirrus: ahead of fronts, over deep convection, along the jets; streaks come from the longest trace
        ci = 1.7 * _s(.35, 1.9, .55 * g[0] + .5 * g[1] + .75 * fr + .8 * deep + .3 * cyc) * (.35 + .65 * _s(-1.2, 1.2, g2)) * dry + 1.2 * hmask * _s(.2, 1.2, .8 + .5 * g[1] - .6 * (1 - hmask))
        out[q, 0] = tau; out[q, 1] = top * (1 + .12 * g2); out[q, 2] = ci; out[q, 3] = max(tdeep - 12, 0.) + .6 * max(tf - 9, 0.) + .5 * max(htau - 15, 0.)
    return out

@njit(parallel=True, cache=True, fastmath=True)
def surface(P, seed, px_km):
    """A stand-in for the planet-surfaces job: height field (km, sea at 0) from warped noise."""
    out = np.zeros(P.shape[0], np.float32); o = max(3, int(np.log2(max(3500. / px_km, 2.)) + 1))
    for q in prange(P.shape[0]):
        x, y, z = P[q, 0] * 1.55, P[q, 1] * 1.55, P[q, 2] * 1.55; a = fbm(x + 9, y, z, seed + 71, 5); b = fbm(x, y + 5, z, seed + 72, 5)
        h = fbm(x + .28 * a, y + .28 * b, z + .2 * a, seed + 73, o, .56); rg = 1 - abs(fbm(2.4 * x, 2.4 * y, 2.4 * z, seed + 74, o, .55)); e = h - .52
        out[q] = 1.3 * e + (2.6 * rg**3 * _s(0., .5, e) if e > 0 else 0.)
    return out

def weather(P, t, seed=11, px_km=20., trace_grid=None):
    """Cloud channels at unit vectors P. trace_grid: width of a longitude-latitude page for the smooth trace, as the GPU would bake it."""
    W = 3.4 * DAY; life = np.array([3. * DAY, 1.25 * DAY, .5 * DAY, .2 * DAY]); G = [generations(t, l) for l in life]; ages = sorted({W, *(q[1] for g in G for q in g)}); ia = {a: i for i, a in enumerate(ages)}
    V, D, info = storms(t, seed); jet = np.stack([np.radians(np.linspace(-90, 90, 721)), np.interp(np.linspace(-90, 90, 721), JET[:, 0], JET[:, 1]), np.interp(np.abs(np.linspace(-90, 90, 721)), [0, 12, 30, 45, 90], [.3, .3, .5, .9, .8])], -1)
    eddy = np.array([[R / 1.5e6, 9., 3 * DAY, 0.], [R / 5e5, 5., 1.2 * DAY, 0.]]); tr = lambda Q: trace(Q, t, np.array(ages), 5400., R, jet, V, D, eddy, np.zeros(5), seed)
    if trace_grid:
        Q, _, _ = lonlat_grid(trace_grid, trace_grid // 2); X = _sample((tr(Q) - Q[:, None]).astype(np.float32).reshape(trace_grid // 2, trace_grid, len(ages), 3), P)
        X += P[:, None]; X /= np.linalg.norm(X, axis=-1, keepdims=True)
    else: X = tr(P)
    Xg = np.stack([np.stack([X[:, ia[q[1]]] for q in g], 1) for g in G], 1); idx = np.array([[q[0] for q in g] for g in G]); wt = np.array([[q[2] for q in g] for g in G])
    land = np.clip(surface(P, seed, 40.) * 8, 0, 1).astype(np.float32)
    return _clouds(P, Xg, wt, idx, X[:, ia[W]], V, info, COVER, land, seed, px_km, np.zeros(1)), (V, info)

@njit(parallel=True, cache=True, fastmath=True)
def _sample(M, P):
    """Bilinear read of a longitude-latitude page."""
    H, Wd = M.shape[:2]; out = np.empty((P.shape[0],) + M.shape[2:], np.float32)
    for q in prange(P.shape[0]):
        x = (np.arctan2(P[q, 1], P[q, 0]) + np.pi) / (2 * np.pi) * Wd - .5; y = (np.pi / 2 - np.arcsin(min(max(P[q, 2], -1.), 1.))) / np.pi * H - .5
        i = int(np.floor(x)); j = min(max(int(np.floor(y)), 0), H - 2); fx = x - i; fy = min(max(y - j, 0.), 1.); a = i % Wd; b = (i + 1) % Wd
        out[q] = (M[j, a] * (1 - fx) + M[j, b] * fx) * (1 - fy) + (M[j + 1, a] * (1 - fx) + M[j + 1, b] * fx) * fy
    return out
