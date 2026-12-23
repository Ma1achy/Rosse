"""Grain optics. Small grains: the renderer's own Draine table (grain-optics.json, R_V 5.5), so a disc and the galaxy's dust agree.
Large grains: our Mie solver over a power law of sizes. EXACT for spheres; the optical constants of the mixture are PRIOR
(n 2.3, k 0.02 at 1 mm SECONDHAND), checked against published 1.25 mm opacities."""
import json, os
from functools import lru_cache
import numpy as np
from numba import njit

_HERE = os.path.dirname(os.path.abspath(__file__))
_G = json.load(open(os.path.join(_HERE, '../../../src/photometric/physics/data/grain-optics.json')))
_L = np.array(_G['lambdaUm']); _ROW = 2
# cm2 of V extinction per gram of dust: sigma_V per H over 1.4 m_H / (gas to dust)
KV_SMALL = _G['cExtVPerH'][_ROW] * _G['gasToDust'][_ROW] / (1.4 * 1.6735e-24)

# Mixture of ice, silicate, troilite and organics: wavelength um, n, k.
NK = np.array([(0.10, 1.55, .25), (0.30, 1.62, .09), (0.55, 1.65, .06), (1.0, 1.66, .05), (2.2, 1.70, .045), (3.1, 1.70, .18), (5, 1.72, .06),
               (8, 1.52, .12), (10, 1.65, .42), (13, 1.72, .25), (20, 1.95, .45), (30, 2.10, .45), (45, 2.35, .60), (70, 2.40, .35), (100, 2.40, .25),
               (200, 2.35, .12), (500, 2.30, .045), (1000, 2.30, .020), (3000, 2.30, .010), (10000, 2.30, .006)])
RHO = 1.675                                                                   # g/cm3 of the solid mixture, SECONDHAND


@njit(cache=True)
def mie(x, n, k):
    """Extinction, scattering efficiency and mean cosine of a sphere (Bohren & Huffman's recurrences)."""
    m = complex(n, k); mx = m * x
    stop = int(x + 4 * x**(1 / 3) + 2); nmx = int(max(stop, abs(mx)) + 16)
    d = np.zeros(nmx + 2, np.complex128)
    for i in range(nmx, 0, -1):
        d[i - 1] = i / mx - 1 / (d[i] + i / mx)
    p0, p1 = np.cos(x), np.sin(x); c0, c1 = -np.sin(x), np.cos(x)
    qs = qe = g = 0.0; a_, b_ = 0j, 0j; xi1 = complex(p1, -c1)
    for i in range(1, stop + 1):
        p = (2 * i - 1) * p1 / x - p0; c = (2 * i - 1) * c1 / x - c0; xi = complex(p, -c)
        t = d[i] / m + i / x; a = (t * p - p1) / (t * xi - xi1)
        t = d[i] * m + i / x; b = (t * p - p1) / (t * xi - xi1)
        qs += (2 * i + 1) * (abs(a)**2 + abs(b)**2); qe += (2 * i + 1) * (a + b).real
        g += (2 * i + 1) / (i * (i + 1)) * (a * b.conjugate()).real
        if i > 1: g += (i - 1) * (i + 1) / i * (a_ * a.conjugate() + b_ * b.conjugate()).real
        a_, b_ = a, b; p0, p1, c0, c1, xi1 = p1, p, c1, c, xi
    qs *= 2 / x**2; qe *= 2 / x**2
    return qe, qs, 4 / x**2 * g / max(qs, 1e-300)


def constants(um):
    x = np.log(NK[:, 0]); u = np.log(um)
    return float(np.interp(u, x, NK[:, 1])), float(np.exp(np.interp(u, x, np.log(NK[:, 2]))))


@lru_cache(None)
def sizes(um, a_max, a_min=0.05, q=3.5):
    """(k_abs, k_sca, g) in cm2 per gram of dust for n(a) ~ a^-q between a_min and a_max (um)."""
    a = np.geomspace(a_min, a_max, max(int(26 * np.log10(a_max / a_min)), 24)); n, k = constants(um)
    w = a**(1 - q) * a                                                        # dn/dln a
    Q = np.array([mie(min(2 * np.pi * x / um, 3000.0), n, k) for x in a])
    area = np.pi * a**2 * w; mass = 4 / 3 * np.pi * RHO * a**3 * w * 1e-4     # um -> cm: the ratio carries 1e-4
    I = lambda y: np.trapezoid(y, np.log(a))
    ks = I(area * Q[:, 1]) / I(mass)
    return I(area * (Q[:, 0] - Q[:, 1])) / I(mass), ks, I(area * Q[:, 1] * Q[:, 2]) / I(area * Q[:, 1])


def small(um):
    """The renderer's grains: (k_abs, k_sca, g), cm2/g."""
    f = lambda key: float(np.interp(np.log(um), np.log(_L), _G[key][_ROW]))
    k = float(np.exp(np.interp(np.log(um), np.log(_L), np.log(_G['kRel'][_ROW])))) * KV_SMALL
    if um > _L[-1]: k *= (um / _L[-1])**-2
    w = f('albedo')
    return k * (1 - w), k * w, f('g')


def large(um, a_max=1000.0):
    return sizes(float(um), float(a_max))


def optics(um, a_max=1000.0):
    """Row per population: k_abs, k_sca, g."""
    return np.array([small(um), large(um, a_max)])


if __name__ == '__main__':
    print('KV', KV_SMALL)
    for x, n, k, name in ((10, 1.5, 0, 'B&H water-like'), (0.01, 1.5, 0, 'rayleigh')):
        print(name, mie(x, n, k), 8 / 3 * x**4 * ((n * n - 1) / (n * n + 2))**2)
    for um in (.45, .545, .62, 1.25, 1.65, 2.2, 10, 25, 100, 870, 1250, 3000):
        s, l = optics(um); print(um, 'small', np.round(s, 4), 'large', np.round(l, 4), 'albedo', round(l[1] / (l[0] + l[1]), 3))
