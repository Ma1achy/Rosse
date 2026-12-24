"""The mended mass model. Every number comes from dynamics, star counts or red-clump maps; none from microlensing.

The fault in galaxy.py (and in milky-way.ts): the bulge mass 1.55e10 Msun is ALL stars in the central box, disc stars included,
but a full exponential disc was then added on top. So the disc's middle was counted twice: 1.84e10 Msun of stars in the box
against 1.52e10 measured, and 2.05e10 Msun of disc inside 5 kpc against 1.29e10 (Portail and others 2017). Besides that, one
exponential ellipsoid makes the ends of the bar far too thin: 0.21 kpc at 1.1 kpc along it against a measured 0.56.

The mend
  disc     as before outside R0; inside, thin and thick columns stop rising. R0 is solved from 1.29e10 Msun inside 5 kpc.
  bulge    mid-plane density falls as exp(-s), s^2 = (u/.70)^2 + (v/.44)^2; height along the bar .18 .25 .56 .46 kpc at
           0, .525, 1.125, 1.725 kpc (Wegg & Gerhard 2013). Mass solved so that the box holds 1.32e10 smooth stars + .2e10 at the centre.
  long bar thin, .18 kpc high, 5 kpc half-length (Wegg, Gerhard & Portail 2015); mass = 1.88e10 less the bulge.
  centre   .2e10 Msun, nuclear disc. Its size is PRIOR (0.09 kpc scale length, 0.045 kpc height) and matters only within 1 degree."""
import base, functools, numpy as np
import galaxy as G

BOX = (2.2, 1.4, 1.2)                                  # half sides, kpc, along, across, up
SMOOTH, CENTRE, BAR_ALL, DISC5, DYN = 1.32e10, .2e10, 1.88e10, 1.29e10, 1.85e10      # Portail and others 2017 (SEARCH)
HU, HH = np.array([0, .525, 1.125, 1.725]), np.array([.18, .25, .56, .46])           # Wegg & Gerhard 2013 (SEARCH)
_old = G.density


def _disc(R, z, r0):
    """Thin and thick discs of galaxy.py with the columns held level inside r0."""
    Q = np.maximum(R, r0); a = G._thin / (4 * np.pi * 2.6**2 * .3); b = G._thin * G.THICK * (2.0 / 2.6)**2 / (4 * np.pi * 2.0**2 * .9)
    return a * np.exp(-Q / 2.6 - np.abs(z) / .3), b * np.exp(-Q / 2.0 - np.abs(z) / .9)


def _bulge(u, v, z):
    u = np.abs(u); h = np.interp(u, HU, HH); s = np.sqrt((u / .70)**2 + (v / .44)**2); return np.exp(-s - np.abs(z) / h)


def _long(u, v, z):
    """Fades in where the bulge ends and out at 5 kpc; width PRIOR."""
    u = np.abs(u); return np.exp(-.5 * (v / .5)**2 - np.abs(z) / .18 - u / 3.) / (1 + np.exp((u - 4.8) / .2)) / (1 + np.exp((1.8 - u) / .2))


def _grid(n, U, V, Z):
    g = [(np.arange(n) + .5) / n * a for a in (U, V, Z)]; return (*np.meshgrid(*g, indexing='ij'), 8 * U * V * Z / n**3)


@functools.lru_cache(None)
def fit():
    """(r0, bulge, long bar): one number from each measured mass."""
    def inside5(r0): R = (np.arange(4000) + .5) / 4000 * 5; a, b = _disc(R, 0., r0); return ((a * .6 + b * 1.8) * 2 * np.pi * R).sum() * 5 / 4000
    lo, hi = 0., 5.
    for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if inside5(m) > DISC5 else (lo, m)
    r0 = (lo + hi) / 2; u, v, z, dv = _grid(120, *BOX); d = np.hypot(u, v); disc = sum(a.sum() for a in _disc(d, z, r0)) * dv
    lb = _long(u, v, z).sum() * dv; U, V, Z, dV = _grid(150, 7., 4., 6.); B, L = _bulge(U, V, Z).sum() * dV, _long(U, V, Z).sum() * dV
    bb = _bulge(u, v, z).sum() * dv                      # box: b bb + l lb = SMOOTH - disc;   everywhere: b B + l L = BAR_ALL - CENTRE
    b, l = np.linalg.solve([[bb, lb], [B, L]], [SMOOTH - disc, BAR_ALL - CENTRE]); return r0, b, l


def density(p):
    """As galaxy.density: Msun/kpc^3 of thin, thick, bulge and bar, halo, dark."""
    out = _old(p); x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); R = np.hypot(x, y); u, v = G._bar(x, y); r0, b, l = fit()
    out[0], out[1] = _disc(R, z, r0)
    out[2] = b * _bulge(u, v, z) + l * _long(u, v, z) + CENTRE / (4 * np.pi * .09**2 * .045) * np.exp(-R / .09 - np.abs(z) / .045); return out


def use(name='mended'):
    """Choose the mass model that galaxy.py, finder.py and this folder read: 'mended' or 'milky-way.ts'."""
    G.density = density if name == 'mended' else _old


def box(dens):
    """Mass in the box by component, and disc mass inside 5 kpc (Msun)."""
    u, v, z, dv = _grid(120, *BOX); c, s = np.cos(G.BAR), np.sin(G.BAR); m = dens(np.stack([c * u - s * v, s * u + c * v, z], -1)).sum((1, 2, 3)) * dv
    R, Z, _, _ = _grid(1, 1, 1, 1); R = (np.arange(600) + .5) / 600 * 5; Z = (np.arange(800) + .5) / 800 * 8; r, h = np.meshgrid(R, Z, indexing='ij')
    d = (dens(np.stack([r, 0 * r, h], -1))[:2] * 4 * np.pi * r).sum() * 5 / 600 * 8 / 800; return m, d
