"""Single stars as sources: mass, phase, radius and brightness by band, with dust in front. APPROXIMATE.

Dwarfs: a short main-sequence table (PRIOR: usual field-dwarf values, as in Pecaut & Mamajek 2013). Later phases take fixed shares
of the life used in galaxy.census (10 Gyr m^-2.5), so the number of giants follows from the mass function and is not set by hand.
Bands: V, I (Cousins, Vega), H (Vega), E = Euclid I_E (AB), W = Roman F146 (AB), Z = F087 (AB), K = F213 (AB)."""
import base, functools, numpy as np
import galaxy as G

BANDS = 'VIHEWZK'; V, I, H, E, W, Z, K = range(7)
# mass, radius, M_V, M_I, M_H (Vega)
_T = np.array([[.08, .10, 19.3, 14.7, 10.7], [.10, .125, 16.6, 12.6, 9.6], [.15, .18, 14.2, 11.0, 8.4], [.20, .22, 13.0, 10.1, 7.7], [.30, .31, 11.6, 9.0, 6.85],
               [.40, .39, 10.7, 8.35, 6.3], [.50, .48, 9.7, 7.65, 5.8], [.60, .60, 8.6, 6.95, 5.2], [.70, .70, 7.4, 6.2, 4.75], [.80, .77, 6.5, 5.6, 4.35], [.90, .87, 5.7, 4.95, 3.95],
               [1.0, 1.0, 4.83, 4.12, 3.35], [1.1, 1.13, 4.35, 3.72, 3.05], [1.25, 1.3, 3.8, 3.3, 2.75], [1.5, 1.6, 2.9, 2.5, 2.1], [2., 1.8, 1.7, 1.55, 1.4], [3., 2.3, .2, .2, .2], [6., 3.5, -1.2, -1.0, -.7], [15., 6., -3.8, -3.5, -3.1]])
# after the main sequence, by share of life: share, radius, M_V, M_I, M_H: turn-off, foot of the giant branch, up it, tip; then clump
_G = np.array([[.80, 1.55, 4.0, 3.35, 2.65], [.90, 2.0, 3.75, 2.95, 2.05], [.935, 3.2, 3.35, 2.35, 1.3], [.965, 5.5, 2.5, 1.45, .3], [.980, 9., 1.6, .5, -.8], [.9865, 25., .1, -1.4, -3.], [.9885, 90., -.8, -3.6, -6.], [.9886, 10.5, 1.0, -.12, -1.4], [1.0, 11., .95, -.17, -1.5]])
_LAM = {W: (.93, 2.0), E: (.53, .92)}                         # microns; the wide bands redden within themselves
EXT = np.array([1., .56, .16, .72, .22, .47, .09])              # A_band / A_V for the steep law towards the bulge (PRIOR)


@functools.lru_cache(None)
def _wide(band):
    lam = np.linspace(*_LAM[band], 60); a = np.where(lam > .9, .075 * (np.maximum(lam, .9) / 2.15)**-2.1, 1.05 - 1.35 * (lam - .53)); av = np.r_[np.linspace(0, 10, 41), np.linspace(11, 80, 70)]       # A_K / A_V = .075, power 2.1 (PRIOR)
    return av, np.array([-2.5 * np.log10(np.mean(10**(-.4 * a * x))) for x in av])


def ext(band, av):
    """Dimming of a band behind A_V. In a wide band the blue half goes first, so the dimming grows more slowly than A_V."""
    return np.interp(av, *_wide(band)) if band in _LAM else EXT[band] * np.asarray(av)


def bands(v, i, h):
    """AB magnitudes of the wide space bands from V, I, H by interpolation in log wavelength (PRIOR zero-point shifts)."""
    ia, ha, va = i + .43, h + 1.37, v; w = .55 * ha + .45 * ia - .12 * np.clip(ia - ha, -1, 2); return np.stack([v, i, h, .55 * ia + .45 * (va * .55 + ia * .45), w, ia - .1 * (ia - ha), ha + .25], -1)


def star(m, age):
    """Radius (Rsun) and absolute magnitudes (..., 7) of a star of initial mass m at age (Gyr); share of life f. Dead stars: inf."""
    m, age = np.broadcast_arrays(np.asarray(m, float), np.asarray(age, float)); f = age / (10 * m**-2.5); lm = np.log(m); T = np.log(_T[:, 0])
    ms = np.stack([np.interp(lm, T, _T[:, k]) for k in range(1, 5)], -1); g = np.minimum(f, .8); slow = np.clip((m - .6) / .3, 0, 1)
    r = ms[..., 0] * (1 + .45 * slow * (g - .45)); mag = ms[..., 1:] - (1.25 * slow * (g - .45))[..., None]
    pg = np.stack([np.interp(f, _G[:, 0], _G[:, k]) for k in range(1, 5)], -1); blend = np.clip((f - .8) / .1, 0, 1)[..., None]     # joins the main sequence smoothly
    old = np.stack([r, *np.moveaxis(mag, -1, 0)], -1); x = np.where(f[..., None] > .8, old * (1 - blend) + pg * blend, old)
    out = bands(x[..., 1], x[..., 2], x[..., 3]); return x[..., 0], np.where((f < 1)[..., None], out, np.inf), f


@functools.lru_cache(None)
def library(old, n=30000):
    """Living stars per solar mass of a population: dict(m, w, r, mag, mass now). old: 10 Gyr, else evenly spread over 0 to 10 Gyr. Companions add light."""
    x = (np.arange(n) + .5) / n; u = np.modf(np.arange(n) * .6180339887498949)[0]; v = np.modf(np.arange(n) * .7548776662466927)[0]
    lg = np.log(.08) + x * np.log(15 / .08); m = np.exp(lg); fm = np.where(m < .5, (m / .08)**-1.3, (.5 / .08)**-1.3 * (m / .5)**-2.3) * m * np.log(15 / .08) / n
    # more points where giants are made: the range of masses that are dying now, for the old population
    age = np.full(n, 10.) if old else 10 * u
    if old:
        k = n // 2; m2 = np.linspace(.90, 1.0, k); w2 = (.5 / .08)**-1.3 * (m2 / .5)**-2.3 * (.10 / k); keep = (m < .90) | (m > 1.0); m = np.r_[m[keep], m2]; fm = np.r_[fm[keep], w2]; age = np.full(len(m), 10.); v = np.modf(np.arange(len(m)) * .7548776662466927)[0]
    r, mag, f = star(m, age); mm, N, kind = G.census(old, n=4000); ref = N[kind == G.STAR].sum(); live = f < 1; w = fm * live; w = w * ref / w.sum()     # same stars per Msun as the lenses
    two = v < G.multiplicity(m); q = .1 + .9 * v / np.maximum(G.multiplicity(m), 1e-9); r2, mag2, _ = star(np.maximum(m * q, .08), age); flux = 10**(-.4 * mag) + np.where(two[:, None], 10**(-.4 * mag2), 0)
    s = np.where(live)[0]; return dict(m=m[s], w=w[s], r=r[s], mag=-2.5 * np.log10(flux[s]), f=f[s], q=np.where(two, q, 0)[s])


# --- dust ------------------------------------------------------------------------------------------
def dust(l, b, d, scale=1.):
    """A_V to distance d (kpc, increasing array from 0). A layer 0.10 kpc high, 3.2 kpc long, 0.68 mag/kpc in the plane at the Sun (set by E(B-V) = 0.55 at l 1.14, b -4.18, SEARCH), with the gas-poor hole
    inside the bar's reach (R < 3.5 kpc). PRIOR; smooth, so it cannot show the real patchiness."""
    p = G.SUN + np.asarray(d)[:, None] * G.direction(l, b); R = np.hypot(p[:, 0], p[:, 1]); k = .68 * scale * np.exp(-(R - 8.2) / 3.2 - np.abs(p[:, 2]) / .10) / (1 + np.exp((3.5 - R) / .25)); k = k + 3.6 * scale * np.exp(-(np.maximum(R, 3.5) - 8.2) / 6. - np.abs(p[:, 2]) / .022) * np.clip(1.15 - R / 8.2, 0, 1) + 13. * scale * np.exp(-R / .15 - np.abs(p[:, 2]) / .03)      # molecular layer and central zone: A_V about 30 to the centre (PRIOR)
    return np.r_[0, np.cumsum((k[1:] + k[:-1]) / 2 * np.diff(d))]


class Sight:
    """All stars on one sight line: counts per square degree, and draws of stars brighter than a limit."""
    def __init__(self, l, b, scale=1., dmax=16., nd=400):
        self.l, self.b = l, b; self.d = np.linspace(0, dmax, nd + 1); self.av = dust(l, b, self.d, scale); self.dm = 5 * np.log10(np.maximum(self.d, 1e-3) * 100)
        self.u = G.direction(l, b); self.rho = G.density(G.SUN + self.d[:, None] * self.u)[:4]; self.vol = self.d**2 * (np.pi / 180)**2 * dmax / nd      # kpc^3 per square degree

    def _lib(self, c): return library(G.OLD[c])

    def counts(self, band, lim):
        """Stars per square degree brighter than lim (system light, companions included), by component and distance."""
        out = np.zeros((4, len(self.d)))
        for old in (False, True):
            L = library(old); o = np.argsort(L['mag'][:, band]); cw = np.r_[0, np.cumsum(L['w'][o])]; n = cw[np.searchsorted(L['mag'][o, band], lim - self.dm - ext(band, self.av))]
            for c in range(4):
                if G.OLD[c] == old: out[c] = n * self.rho[c] * self.vol
        return out

    def draw(self, n, rng, band=I, lim=21.):
        """n stars brighter than lim: dict(D, comp, x, v, mag (n, 7) as seen, r, m, abs)."""
        N = self.counts(band, lim); i = rng.choice(N.size, n, p=N.ravel() / N.sum()); c, j = np.divmod(i, len(self.d)); D = np.maximum(self.d[j] + (rng.random(n) - .5) * self.d[1], .02); k = np.zeros(n, int)
        for old in (False, True):
            L = library(old); o = np.argsort(L['mag'][:, band]); cw = np.r_[0, np.cumsum(L['w'][o])]; s = np.array(G.OLD)[c] == old
            top = cw[np.searchsorted(L['mag'][o, band], lim - self.dm[j[s]] - ext(band, self.av)[j[s]])]; k[s] = o[np.clip(np.searchsorted(cw, rng.random(s.sum()) * top) - 1, 0, len(o) - 1)]
        pick = lambda q: np.where((np.array(G.OLD)[c])[(...,) + (None,) * (library(True)[q].ndim - 1)], library(True)[q][np.minimum(k, len(library(True)['m']) - 1)], library(False)[q][np.minimum(k, len(library(False)['m']) - 1)])
        ab = pick('mag'); p = G.SUN + D[:, None] * self.u; vis = ab + (5 * np.log10(D * 100))[:, None] + np.stack([ext(q, np.interp(D, self.d, self.av)) for q in range(7)], -1)
        return dict(D=D, comp=c, x=p, v=G.velocity(p, c, rng.normal(size=(n, 3))), mag=vis, abs=ab, r=pick('r'), m=pick('m'), total=N.sum())

    def source(self, band=I, lim=21.):
        """The hook galaxy.sightline takes."""
        def f(n, rng, u): s = self.draw(n, rng, band, lim); return s['D'], s['v']
        return f
