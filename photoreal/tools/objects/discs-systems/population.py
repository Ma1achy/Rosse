"""Many systems, turned into the numbers surveys publish. Run: python population.py [stars per class]"""
import math, sys, json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from core import *
import system as sy

KINDS = {'F': (1.2, 1.4), 'G': (0.9, 1.1), 'K': (0.6, 0.85), 'M': (0.2, 0.55)}
COLS = 'star m rstar kind period radius mass a e gas inc node'.split()


def _some(args):
    cls, start, n = args
    lo, hi = KINDS[cls]; r = Rand(0xD15C5 + 977 * ord(cls))
    rows, stars = [], []
    for i in range(start, start + n):
        m = lo + (hi - lo) * r.u(1, i, 0)
        feh = -0.03 + 0.18 * r.n(1, i, 1)                                     # Kepler field: mean near solar, 0.18 dex
        age = min(1000 + 8000 * r.u(1, i, 2), 0.85 * 1e4 * m**-2.5)
        key = (ord(cls) << 40) | (i * 2654435761 & 0xFFFFFFFF)
        s = sy.at(sy.mature(m, feh, key), m, feh, key, age, belts=False)
        stars.append((i, m, s.star_radius, feh))
        for p in s.planets:
            rows.append((i, m, s.star_radius, ('hot_giant', 'compact', 'rocky', 'icy', 'giant', 'embryo').index(p.kind), p.period, p.radius, p.mass, p.a, p.e, p.gas, p.inc, p.node))
    return rows, stars


def draw(cls, n):
    step = 1000
    with ProcessPoolExecutor(4) as ex:
        parts = list(ex.map(_some, [(cls, k, min(step, n - k)) for k in range(0, n, step)]))
    a = np.array([r for p in parts for r in p[0]])
    return {c: a[:, i] for i, c in enumerate(COLS)}, np.array([r for p in parts for r in p[1]])


def rate(d, n, r, p, key='radius'):
    return float(np.sum((d[key] >= r[0]) & (d[key] < r[1]) & (d['period'] >= p[0]) & (d['period'] < p[1])) / n)


def transits(d, n, seed=1):
    """A simple Kepler: random views, impact below 1, summed signal over 7.1 sigma, at least 3 transits in 4 yr of 0.9 duty."""
    rng = np.random.default_rng(seed)
    cosv, phi = rng.uniform(-1, 1, n), rng.uniform(0, 2 * np.pi, n)
    noise = 90 * 10**rng.normal(0, 0.22, n)                                  # ppm in 6 hours, PRIOR for Kp about 14.5
    s = d['star'].astype(int) - int(d['star'].min())
    sinv = np.sqrt(1 - cosv[s]**2)
    # cos(angle between orbit normal and viewer)
    ci = np.cos(d['inc']) * cosv[s] + np.sin(d['inc']) * sinv * np.cos(phi[s] - d['node'])
    f = rng.uniform(0, 2 * np.pi, len(s)); rr = d['a'] * (1 - d['e']**2) / (1 + d['e'] * np.cos(f))
    rs = d['rstar'] * RSUN / AU
    b = np.abs(ci) * rr / rs
    dur = 24 * d['period'] / np.pi * rs / d['a'] * np.sqrt(np.maximum(1 - b * b, 0)) * np.sqrt(1 - d['e']**2) / (1 + d['e'] * np.cos(f))
    depth = 1e6 * (d['radius'] * REARTH / (d['rstar'] * RSUN))**2
    count = 1400 * 0.9 / d['period']
    snr = depth / noise[s] * np.sqrt(np.maximum(dur, 0.1) / 6 * count)
    p_det = 1 / (1 + np.exp(-(snr - 8.5) / 1.0))
    seen = (b < 1) & (count > 3) & (rng.uniform(size=len(s)) < p_det)
    per_star = np.bincount(s[seen], minlength=n)
    return seen, np.bincount(per_star, minlength=9)


def valley_slope(d):
    """Fit log R = m log P + a to the emptiest line between the two size groups."""
    ok = (d['period'] > 3) & (d['period'] < 100) & (d['radius'] > 1) & (d['radius'] < 4) & (d['kind'] == 1)
    x, y = np.log10(d['period'][ok] / 10), np.log10(d['radius'][ok])
    best = (1e9, 0, 0)
    for m in np.linspace(-0.25, 0.1, 71):
        for a in np.linspace(0.18, 0.36, 73):
            z = (y - m * x - a) / 0.025
            v = np.exp(-0.5 * z * z).sum()
            if v < best[0]: best = (v, m, a)
    return best[1], best[2]


def near_resonance(m_range, ages, n=4000):
    out = {}
    for age in ages:
        hit = tot = 0
        for i in range(n):
            key = 0x5E50000 + i; m = m_range
            s = sy.at(sy.mature(m, 0.0, key), m, 0.0, key, age, belts=False)
            ps = [p for p in s.planets if p.kind == 'compact' and p.period < 200]
            for p, q in zip(ps, ps[1:]):
                r = q.period / p.period; tot += 1
                hit += any(-0.015 <= r * v / u - 1 <= 0.03 for u, v in ((2, 1), (3, 2), (4, 3), (5, 4), (6, 5)))
        out[age] = hit / tot
    return out


def report(n=20000):
    out = {}
    D = {c: draw(c, n) for c in KINDS}
    for c, (d, st) in D.items():
        k = {}
        k['0.5-16 Re, P<400 d'] = rate(d, n, (0.5, 16), (0.78, 400))
        k['1-4 Re, P<200 d'] = rate(d, n, (1, 4), (0.5, 200))
        k['1-1.5 Re, P<50 d'] = rate(d, n, (1, 1.5), (0.5, 50))
        k['1.5-2 Re, P<50 d'] = rate(d, n, (1.5, 2), (0.5, 50))
        k['1-1.75 Re, P<100 d'] = rate(d, n, (1, 1.75), (0.5, 100))
        k['1.75-4 Re, P<100 d'] = rate(d, n, (1.75, 4), (0.5, 100))
        sel = (d['radius'] > 1) & (d['radius'] < 4) & (d['period'] < 400)
        has = np.unique(d['star'][sel]); k['stars with 1-4 Re inside 400 d'] = len(has) / n
        k['such planets per such star'] = float(sel.sum() / len(has))
        big = d['mass'] > 30
        g = (d['kind'] == 4) & big; k['giants 2-8 au'] = float(np.sum(g & (d['a'] > 2) & (d['a'] < 8)) / n)
        k['giants 8-32 au'] = float(np.sum(g & (d['a'] > 8) & (d['a'] < 32)) / n)
        k['stars with giant 0.1-100 au'] = len(np.unique(d['star'][g & (d['a'] < 100)])) / n
        k['stars with >1 MJ 0.1-100 au'] = len(np.unique(d['star'][g & (d['mass'] > MJUP) & (d['a'] < 100)])) / n
        k['hot giants'] = float(np.sum((d['mass'] > 60) & (d['period'] < 10)) / n)
        k['1-30 Me, 1.5-15 au'] = float(np.sum((d['mass'] > 1) & (d['mass'] < 30) & (d['a'] > 1.5) & (d['a'] < 15)) / n)
        lum = np.interp(d['m'], [0.2, 0.4, 0.55, 0.7, 0.85, 1, 1.2, 1.4], [0.005, 0.021, 0.055, 0.16, 0.4, 1, 2.1, 3.9])
        fl = lum / d['a']**2
        k['0.5-1.5 Re in habitable zone (0.36-1.1 suns)'] = float(np.sum((d['radius'] > 0.5) & (d['radius'] < 1.5) & (fl > 0.36) & (fl < 1.1)) / n)
        inner = set(np.unique(d['star'][(d['mass'] > 2) & (d['mass'] < 30) & (d['a'] < 1)]))
        outer = set(np.unique(d['star'][(d['mass'] > 30) & (d['a'] > 0.23) & (d['a'] < 10)]))
        k['P(outer giant)'] = len(outer) / n
        k['P(outer giant | inner small)'] = len(inner & outer) / max(len(inner), 1)
        k['P(inner small)'] = len(inner) / n
        k['P(inner small | outer giant)'] = len(inner & outer) / max(len(outer), 1)
        k['valley slope, offset at 10 d'] = valley_slope(d)
        out[c] = k
    d, st = D['G']
    fgk = {c: np.concatenate([D[x][0][c] + (i * n if c == 'star' else 0) for i, x in enumerate('FGK')]) for c in COLS}
    seen, mult = transits(fgk, 3 * n)
    out['transiting multiplicity 1..6'] = (mult[1:7] / mult[1]).round(3).tolist()
    out['transiting systems per 1000 stars'] = float(mult[1:].sum() / (3 * n) * 1000)
    out['planets within 3 % of resonance, by age Myr'] = near_resonance(1.0, (50, 500, 5000), 2500)
    return out, D


if __name__ == '__main__':
    out, _ = report(int(sys.argv[1]) if len(sys.argv) > 1 else 20000)
    keys = list(out['G'])
    print(f"{'':48s}" + ''.join(f'{c:>14s}' for c in KINDS))
    for k in keys:
        f = lambda v: '%.2f,%.2f' % v if isinstance(v, tuple) else '%.3f' % v
        print(f'{k:48s}' + ''.join(f'{f(out[c][k]):>14s}' for c in KINDS))
    for k, v in out.items():
        if k not in KINDS: print(k, v)
