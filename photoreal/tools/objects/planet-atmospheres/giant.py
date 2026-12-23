"""Banded giants: jets, belts, ovals and dyes for one moment. Jet points PRIOR (from memory of Cassini and Voyager profiles)."""
import numpy as np
from numba import njit, prange
from weather import *

JUP = np.array([[-90, 0], [-75, 0], [-67, 22], [-64, 0], [-60.5, 33], [-57, 2], [-52.5, 38], [-49, -3], [-43.5, 40], [-39.5, -10], [-36, 32], [-32, -20], [-27, 45], [-23.5, 0], [-19.5, -60], [-15, -15], [-11, 45], [-7, 140],
                [-3, 95], [0, 80], [3, 88], [7, 105], [10, 60], [14, -8], [17.5, -26], [20.5, 5], [23.5, 155], [27, 10], [31, -30], [35.5, 28], [39, -14], [43, 18], [47.5, 30], [52, -4], [56.5, 24], [60, 0], [64, 16], [70, 0], [90, 0]], float)
SAT = np.array([[-90, 0], [-88, 120], [-84, 5], [-74, 85], [-66, 5], [-60, 105], [-53, 10], [-47, 120], [-40, 20], [-33, 200], [-22, 330], [-10, 380], [-5, 370], [0, 400], [5, 370], [10, 380], [22, 330], [33, 200], [40, 20], [47, 130], [54, 5], [61, 110], [68, 5], [76, 100], [82, 10], [87.5, 130], [90, 0]], float)
NEP = np.array([[-90, 0], [-70, 220], [-55, 20], [-40, -160], [0, -390], [40, -160], [55, 20], [70, 220], [90, 0]], float)
# dye: latitude, belt (1) or zone (0), before the wind mixes it
BELT = np.array([[-90, .75], [-70, .72], [-62, .5], [-56, .65], [-48, .35], [-42, .6], [-37, .3], [-33, .55], [-28.5, .6], [-26, .12], [-21, .05], [-19.3, .75], [-17, 1.], [-13, .7], [-9.5, .95], [-7, .55], [-5, .12], [-1, .1], [0, .28], [1, .1], [5, .1], [7, .5],
                 [8.5, 1.], [13, .98], [16.5, .9], [18, .2], [21, .05], [23, .2], [24.5, .8], [29, .55], [32, .15], [36, .3], [40, .55], [46, .35], [52, .6], [60, .5], [68, .7], [90, .75]], float)

def jet_table(points, scale=1., amp=None, n=1441):
    lat = np.linspace(-90, 90, n); u = np.interp(lat, points[:, 0], points[:, 1]) * scale
    k = np.exp(-.5 * (np.arange(-24, 25) / 7.)**2); k /= k.sum(); u = np.convolve(np.pad(u, 24, mode='edge'), k, 'valid')
    sh = np.abs(np.gradient(u, np.radians(lat))); a = np.ones(n) if amp is None else np.interp(lat, *np.array(amp, float).T)
    return np.stack([np.radians(lat), u, a], -1)

def ovals(jet, radius, seed, t, n=70, giant_spot=True):
    """Long-lived ovals sit where the jets' shear already turns their way: anticyclones and small cyclones."""
    rng = np.random.default_rng(seed); V = []; D = []; lat = np.degrees(jet[:, 0]); vort = -np.gradient(jet[:, 1], jet[:, 0])
    if giant_spot:
        V.append([*unit(-20 + 2.4e-3 * t / DAY, -22.3), 5.6e6 / radius, 115., 1.6, 1.42]); D.append([-4 / radius, 0., 1e9, 1.])
    for i in range(n):
        la = rng.uniform(-68, 68); k = np.searchsorted(lat, la); lo = rng.uniform(-180, 180); size = rng.uniform(.6, 1.6) * 1e6 * (1.6 if abs(la) > 28 else .8)
        if abs(la) < 15 or (giant_spot and abs(la + 22) < 9): continue
        k = np.clip(np.arange(-40, 41) + k, 0, len(lat) - 1); k = k[np.argmax(np.abs(vort[k]))]
        u = np.interp(lat[k], lat, jet[:, 1]); lo += np.degrees(u * t / (radius * np.cos(np.radians(lat[k]))))
        V.append([*unit(lo, lat[k]), size / radius, np.sign(vort[k]) * rng.uniform(25, 60), 1.8, rng.uniform(1.1, 1.5)]); D.append([u / (radius * np.cos(np.radians(lat[k]))), 0., 1e9, 1.])
    if giant_spot:                                          # the row of white ovals near 33 S
        for i in range(8):
            u = -5.; lo = 40 + 23 * i + 4 * rng.normal(); V.append([*unit(lo, -33.2), 1.7e6 / radius, 60., 1.8, 1.25]); D.append([u / radius, 0., 1e9, 1.])
    return np.array(V), np.array(D)

@njit(parallel=True, cache=True, fastmath=True)
def _streaks(X, idx, w, freq, octaves, seed, zs):
    """Two-generation noise read at traced origins X[n, age, 3]."""
    n = X.shape[0]; out = np.zeros(n, np.float32)
    for q in prange(n):
        for h in range(2):
            out[q] += w[h] * fbm(X[q, h, 0] * freq, X[q, h, 1] * freq, X[q, h, 2] * freq * zs, seed + 5003 * idx[h], octaves, .62)
    return out

@njit(parallel=True, cache=True, fastmath=True)
def _lift(D, y, x, P):
    """Origins at fine points from coarsely traced displacements D[row, column, age, 3]."""
    H, W = D.shape[:2]; out = np.empty((x.size,) + D.shape[2:], np.float32)
    for q in prange(x.size):
        j = min(max(int(y[q]), 0), H - 2); i = min(max(int(x[q]), 0), W - 2); b = min(max(y[q] - j, 0.), 1.); a = min(max(x[q] - i, 0.), 1.)
        for k in range(D.shape[2]):
            m = 0.
            for c in range(3): out[q, k, c] = P[q, c] + (D[j, i, k, c] * (1 - a) + D[j, i + 1, k, c] * a) * (1 - b) + (D[j + 1, i, k, c] * (1 - a) + D[j + 1, i + 1, k, c] * a) * b; m += out[q, k, c]**2
            m = 1 / np.sqrt(m)
            for c in range(3): out[q, k, c] *= m
    return out

def field(kind='jupiter', w=2048, t=0., seed=5, lonlat=None, window=None, dt=None, coarse=None):
    """Maps on a longitude-latitude grid (or on points): belt dye 0-1, streak noise, spot dye, vortex shade."""
    P, Lo, La = lonlat_grid(w, w // 2) if lonlat is None else (lonlat, None, None)
    R, pts, sc = {'jupiter': (7.0e7, JUP, 1.), 'saturn': (5.8e7, SAT, 1.), 'neptune': (2.46e7, NEP, 1.)}[kind]
    amp = {'jupiter': [[-90, .9], [-62, .75], [-48, .42], [-35, .38], [-24, .3], [-19, .75], [-13, 1.1], [-7, .5], [0, .22], [6, .55], [11, .9], [16, .55], [21, .22], [26, .45], [35, .36], [46, .45], [62, .75], [90, .9]],
           'saturn': [[-90, .25], [0, .12], [35, .3], [60, .3], [73, .12], [79, .12], [90, .2]], 'neptune': [[-90, .3], [0, .3], [90, .3]]}[kind]
    jet = jet_table(pts, sc, amp); W = window or {'jupiter': 9 * DAY, 'saturn': 7 * DAY, 'neptune': 4 * DAY}[kind]
    vort, drift = ovals(jet, R, seed, t, *{'jupiter': (90, True), 'saturn': (24, False), 'neptune': (5, False)}[kind])
    if kind == 'neptune':
        vort = np.concatenate([vort[:0], [[*unit(10, -22), 5.5e6 / R, 160., 1.6, 1.7]]]); drift = np.array([[-325 / R / .93, 0., 1e9, 1.]])
    km = lambda s: R / (s * 1e3)
    eddy = np.array([[km(9000.), 16., 14 * DAY, 0.], [km(3800.), 15., 6 * DAY, 0.], [km(1700.), 11., 3 * DAY, 0.]])
    # Saturn's hexagon: six waves on the 76 N jet, nearly at rest in the interior's frame
    wave = np.array([np.radians(76.), np.radians(3.5), np.radians(.68), 6., 0.]) if kind == 'saturn' else np.zeros(5)
    life = [W * .9, W * .35]; g = [generations(t, l) for l in life]; ages = sorted({W, *(q[1] for G in g for q in G)}); ia = {a: i for i, a in enumerate(ages)}
    run = lambda Q: trace(Q, t, np.array(ages), dt or W / 110, R, jet, vort, drift, eddy, wave, seed)
    if coarse is None: X = run(P)
    else: Q, shape, y, x = coarse; X = _lift((run(Q) - Q[:, None]).astype(np.float32).reshape(*shape, len(ages), 3), y, x, P)
    get = lambda G: X[:, [ia[q[1]] for q in G]]
    idx = [np.array([q[0] for q in G]) for G in g]; wt = [np.array([q[2] for q in G]) for G in g]
    s1 = _streaks(get(g[0]), idx[0], wt[0], km(14000.), 5, seed + 900, 2.2); s2 = _streaks(get(g[1]), idx[1], wt[1], km(3500.), 5, seed + 1700, 1.6)
    la0 = np.degrees(np.arcsin(np.clip(X[:, ia[W], 2], -1, 1))); 
    def wavy(Q):                                          # latitude measured along the meandering jet
        L = np.arcsin(np.clip(Q[:, 2], -1, 1)); return np.degrees(L - wave[2] * np.cos(wave[3] * (np.arctan2(Q[:, 1], Q[:, 0]) - wave[4] * t)) * np.exp(-.5 * ((L - wave[0]) / wave[1])**2)) if wave[2] else np.degrees(L)
    la0 = wavy(X[:, ia[W]]) if wave[2] else la0; out = dict(lat0=la0, lat=wavy(P), s1=s1, s2=s2, P=P, vort=vort, jet=jet, wave=wave)
    # dye of each vortex: how deep inside it the parcel lives now
    dye = np.zeros(len(P), np.float32); white = np.zeros(len(P), np.float32); ring = np.zeros(len(P), np.float32)
    for k, v in enumerate(vort):
        c = v[:3]; cc = np.hypot(c[0], c[1]); e = (-c[1] * P[:, 0] + c[0] * P[:, 1]) / cc; n = (P[:, 2] - (P @ c) * c[2]) / cc; x = np.where(P @ c > 0, np.sqrt((e / v[6])**2 + n * n) / v[3], 99.)
        if k == 0 and kind in ('jupiter', 'neptune'): dye = np.exp(-(x / 1.02)**6); ring = np.exp(-.5 * ((x - 1.33) / .16)**2)
        elif v[4] * np.sign(c[2]) < 0: white = np.maximum(white, np.exp(-(x / 1.05)**4))
    out.update(spot=dye, white=white, ring=ring); return out
