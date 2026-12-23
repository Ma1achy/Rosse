"""Star spots from the field model, for any job: sphere, flattened star or tidally stretched companion.

    m = SpotSet(seed=3, cover=.18, t_star=4500, companion=(1, 0, 0))      # a spun-up donor; companion = direction of the other star
    T = T_quiet * m.sample(directions, foot)[:, 0]**.25                   # numpy; columns: flux, umbra, penumbra, plage, field (gauss)
    m.c                                                                   # the C struct SpotMap for spot_at() in spots.h

`directions` are unit vectors from the star's centre in its own turning frame, z the spin. On a Roche lobe pass the direction of the surface
point, and multiply the local gravity-darkened flux. Everything follows from (seed, cover, belts, time).

Rules built in: spots come in groups, leading (in the sense of spin) compact and nearer the equator, following broken up (Joy's law, about
.27 degrees of tilt per degree of latitude, 12 degrees of scatter); polarity swaps between hemispheres (Hale); group areas are log-normal; groups keep to
belts of latitude; umbra is about a fifth of a spot's area. With a companion: more groups on the side that faces it, and a high-latitude spot
pushed off the pole, as mapped on AE Aqr and BV Cen (Watson et al. 2006, 2007, search extracts; 18 and 25 % of a hemisphere).
"""
import ctypes as ct
import numpy as np
from look import LIB, arr, fp, f32, unit


class CSpots(ct.Structure): _fields_ = [('np_', ct.c_int), ('px', fp), ('py', fp), ('pz', fp), ('pq', fp), ('bpeak', f32), ('tu', f32), ('tp', f32), ('width', f32), ('seed', ct.c_uint32), ('bmap', fp), ('bv', ct.c_int), ('bu', ct.c_int)]


def contrast(t):
    """Umbra and penumbra over the quiet temperature: the difference grows with temperature (Berdyugina 2005 trend, from memory): 1700 K for the Sun, 400 K for M dwarfs."""
    d = np.interp(t, [2800, 3500, 4300, 5000, 5800, 6500], [250, 480, 950, 1400, 1700, 1900]); return 1 - d / t, 1 - .26 * d / t


class SpotSet:
    def __init__(self, seed=1, cover=.01, t_star=5772., belts=(8, 32), polar=0., companion=None, size=.05, width=None, days=0., life=60.):
        """cover: spotted share of the surface. belts: latitudes in degrees. polar: share of the area in one spot near a pole. size: typical spot radius in stellar radii."""
        self.args = dict(cover=cover, belts=belts, polar=polar, companion=companion, size=size); self.seed = seed; B = 3000.; self.poles = []; self.bpeak = B; want = cover * 4 * np.pi
        if companion is not None: polar = polar or .16; self.pole_lon = np.arctan2(companion[1], companion[0]) + .5; self.lon0 = np.arctan2(companion[1], companion[0])
        else: self.pole_lon = seed * 2.399; self.lon0 = None
        g = np.random.default_rng([seed, 5]); got = 0.; k = 0
        if polar: r = np.sqrt(polar * want / np.pi); self._spot(g, self._dir(np.radians(72), self.pole_lon), r, 1, broken=.5); got += np.pi * r * r
        while got < want and k < 400:
            e = np.random.default_rng([seed, 11, k]); r = min(size * np.exp(e.normal(0, .55)), .35 * np.sqrt(want)); age = days / life + e.random(); gen = int(np.floor(age)); f = age - gen; e = np.random.default_rng([seed, 12, k, gen]); k += 1; grow = min(1., f / .12) * min(1., (1 - f) / .5)      # quick to appear, slow to decay
            lat = np.radians(np.clip(e.normal(np.mean(belts), np.ptp(belts) / 2.6), belts[0] - 6, belts[1] + 12)) * e.choice([-1, 1]); lon = e.uniform(0, 2 * np.pi)
            if self.lon0 is not None and e.random() < .5: lon = self.lon0 + e.normal(0, .55); lat *= e.uniform(.2, 1.)
            got += np.pi * r * r * 2.5                                 # sizes belong to the slot, not the generation, so the list never reshuffles
            if grow > 1e-3: self._group(e, lat, lon, r * np.sqrt(grow))
        p = np.array([q[0] for q in self.poles], np.float32).reshape(-1, 3); q = np.array([q[1] for q in self.poles], np.float32); self.keep = [arr(p[:, i]) for i in range(3)] + [arr(q)]; tu, tp = contrast(t_star); self.t = t_star
        a = self.keep; self.width = width or size * .022; self.c = CSpots(len(q), a[0][1], a[1][1], a[2][1], a[3][1], B, tu, tp, self.width, seed)

    @staticmethod
    def _dir(lat, lon): return np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])

    def _pole(self, at, r, sign, peak):
        """A pole whose field crosses the penumbra's edge (a quarter of the 3000 G peak) at distance r."""
        x = peak / self.bpeak / .25; dep = r / np.sqrt(max(x**(2 / 3) - 1, .05)); self.poles.append((unit(at) * (1 - min(dep, .5)), sign * peak * min(dep, .5)**2, r))

    def _spot(self, g, at, r, sign, broken):
        """One spot as several overlapping tubes, so its outline is never a circle; small pores around it."""
        e = unit(np.cross([0, 0, 1.], at)); f = np.cross(at, e); n = 1 + g.poisson(3.2 * broken + .6); s = g.dirichlet(np.ones(n) * (1.2 if broken > .5 else .6)); s = np.sort(s)[::-1]
        for i, a in enumerate(s): d = g.normal(0, (.34 + .75 * broken) * r, 2) * (i > 0); self._pole(at + d[0] * e + d[1] * f, r * np.sqrt(a) * .98, sign, 2900 - 500 * (i > 1))
        for i in range(g.poisson(2 + 4 * broken)): d = g.normal(0, 1.7 * r, 2); self._pole(at + d[0] * e + d[1] * f, r * g.uniform(.07, .18), sign, 2000)

    def _group(self, g, lat, lon, r):
        h = 1 if lat >= 0 else -1; tilt = .27 * lat + h * np.radians(g.normal(0, 12)); sep = r * g.uniform(2.9, 4.6); m = self._dir(lat, lon); e = unit(np.cross([0, 0, 1.], m)); n = np.cross(m, e); ax = np.cos(tilt) * e - np.sin(tilt) * n                # spin carries +e forward: the leader is there, nearer the equator
        self._spot(g, unit(m + .5 * sep * ax), r, h, .15); fr = g.uniform(.55, .95)
        for i, a in enumerate(np.sort(g.dirichlet(np.ones(4) * .9))[::-1]): d = g.normal(0, .55 * r, 2) * (i + .4); self._spot(g, unit(m - .5 * sep * ax + d[0] * 1.3 * e + d[1] * n), max(r * fr * np.sqrt(a), .12 * r), -h, .6)
        for i in range(9): d = g.normal(0, 1, 2) * r * [2.6, 1.2]; self._pole(m + d[0] * ax + d[1] * np.cross(m, ax), r * .30, h if d[0] > 0 else -h, 420)                              # spread field: plage, no spot

    def sample(self, n, foot=1e-3): a = arr(n); o = np.zeros((len(n), 5), np.float32); LIB.sample_spots(ct.byref(self.c), len(n), a[1], f32(foot), o.ctypes.data_as(fp)); return o

    def covered(self, n=40000):
        """Share of the surface in penumbra or umbra, and the umbra's share of that."""
        i = np.arange(n) + .5; z = 1 - 2 * i / n; a = np.pi * (1 + 5**.5) * i; s = np.sqrt(1 - z * z); o = self.sample(np.stack([s * np.cos(a), s * np.sin(a), z], -1), .004); p = np.maximum(o[:, 1], o[:, 2]); return float(p.mean()), float(o[:, 1].sum() / max(p.sum(), 1e-9))
