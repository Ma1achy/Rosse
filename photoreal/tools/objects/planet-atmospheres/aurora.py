"""Aurora, airglow and lightning. Lines carry their own wavelengths; heights and strengths are in planet-atmospheres.md.
APPROXIMATE: curtains are folded sheets from noise in magnetic coordinates, marched as a transparent glowing volume."""
import numpy as np
from numba import njit, prange
from optics import *
from weather import noise, fbm, unit

# wavelength um, column in a bright curtain (kR), peak km, scale below, scale above: green, red, violet N2+, blue N2+, pink N2 band, H-alpha-like red band
LINES = np.array([[.5577, 100., 112., 7., 28.], [.6300, 16., 245., 38., 70.], [.4278, 20., 106., 7., 26.], [.3914, 55., 106., 7., 26.], [.6700, 45., 97., 4.5, 7.], [.4709, 5., 106., 7., 26.]])
GLOW = np.array([[.5577, .25, 97., 4., 5.], [.6300, .06, 265., 30., 40.], [.5893, .06, 91., 4., 4.], [.68, .6, 87., 4., 4.], [.50, .15, 97., 5., 6.]])
def rayleighs_to_radiance(kR, lam):
    """W m^-2 sr^-1 per kilorayleigh in a line."""
    return kR * 1e3 * 1e10 / (4 * np.pi) * H * C / (lam * 1e-6)
def line_rgb(table):
    """Linear sRGB (cd m^-2) of each line at its listed strength."""
    return np.array([xyz_to_rgb(683. * cie(l[0]) * rayleighs_to_radiance(l[1], l[0])) for l in table])
def volume_norm(l):
    z = np.linspace(60, 800, 7401); return 1 / np.trapezoid(shape(z, l[2], l[3], l[4]), z)
def shape(z, pk, lo, hi):
    """One layer: steep underneath, exponential on top."""
    x = (z - pk) / np.where(z < pk, lo, hi); return np.where(z < pk, np.exp(-np.abs(x)**1.6), np.exp(-np.maximum(x - .15, 0)))

@njit(cache=True, fastmath=True)
def curtain(x, y, z, pole, t, seed, colat, width):
    """Column strength (0-~1.5) of the field line through a point given as a unit vector: an oval of thin folded arcs."""
    c = x * pole[0] + y * pole[1] + z * pole[2]; th = np.degrees(np.arccos(min(max(c, -1.), 1.))); q = (th - colat - 2.2 * noise(x * 3, y * 3, z * 3 + t / 3000., seed)) / width
    if abs(q) > 3: return 0.
    env = np.exp(-q * q); f = 34.; wx = .030 * noise(x * f, y * f, z * f + t / 160., seed + 1) + .008 * noise(4 * x * f, 4 * y * f, 4 * z * f + t / 40., seed + 2)
    u = (th / 57.3 + wx) * 57.3 / 2.8 + 1.0 * noise(x * 8, y * 8, z * 8 + t / 900., seed + 3); d = abs(u - np.floor(u) - .5) * 2.8 * 111.          # km from the nearest arc
    k = np.floor(u); live = min(max(.25 + 1.7 * noise(x * 6 + 7 * k, y * 6, z * 6 + t / 1500., seed + 5), 0.), 1.4); ray = .75 + .50 * max(noise(x * 420, y * 420, z * 420 + t / 9., seed + 4), -.6) + .16 * noise(x * 1500, y * 1500, z * 1500 + t / 3., seed + 6)
    return env * live * (np.exp(-(d / 3.4)**1.3) * max(ray, .05) + .016)

@njit(parallel=True, cache=True, fastmath=True)
def _march(o, d, R, L, norm, A, pole, t, seed, colat, width, G, gn, B, zmax, n):
    m = d.shape[0]; out = np.zeros((m, 3), np.float32)
    for q in prange(m):
        a, b, c = d[q]; x, y, z = o[q]; od = x * a + y * b + z * c; r2 = x * x + y * y + z * z; top = (R + zmax)**2; D = od * od - r2 + top
        if D <= 0: continue
        s0 = max(-od - np.sqrt(D), 0.); s1 = -od + np.sqrt(D); g = od * od - r2 + R * R
        if g > 0 and -od - np.sqrt(g) > 0: s1 = -od - np.sqrt(g)
        N = int(min(max((s1 - s0) / 1.6, 60), n)); h = (s1 - s0) / N; j = (np.sin(q * 12.9898) * 43758.5453) % 1.
        for i in range(N):
            s = s0 + (i + j) * h; X, Y, Z = x + a * s, y + b * s, z + c * s; r = np.sqrt(X * X + Y * Y + Z * Z); ht = r - R
            if ht < 78 or ht > zmax: continue
            for k in range(G.shape[0]):
                w = (ht - G[k, 2]) / (G[k, 3] if ht < G[k, 2] else G[k, 4]); e = gn[k] * np.exp(-w * w) * h
                for v in range(3): out[q, v] += B[k, v] * e
            if ht > 480: continue
            f = curtain(X / r, Y / r, Z / r, pole, t, seed, colat, width)
            if f <= 0: continue
            for k in range(L.shape[0]):
                w = (ht - L[k, 2]) / (L[k, 3] if ht < L[k, 2] else L[k, 4]); e = norm[k] * (np.exp(-np.abs(w)**1.6) if w < 0 else np.exp(-max(w - .15, 0.))) * h * f * (f if k == 4 else 1.)
                for v in range(3): out[q, v] += A[k, v] * e
    return out

def glow(o, d, t=0., seed=3, pole=(0., .19, .98), colat=21., width=3.2, R=6371., strength=1., zmax=420., n=1600, airglow=1.):
    """Light (linear sRGB, cd m^-2) along rays from o (km), added to what lies behind: these gases are transparent."""
    p = np.array(pole, float); p /= np.linalg.norm(p); nm = np.array([volume_norm(l) for l in LINES]); g = GLOW; gn = 1 / (.5 * np.sqrt(np.pi) * (g[:, 3] + g[:, 4])); d = np.ascontiguousarray(d.reshape(-1, 3), float)
    return _march(np.ascontiguousarray(np.broadcast_to(o, d.shape), float), d, R, LINES, nm, line_rgb(LINES) * strength, p, t, seed, colat, width, g, gn, line_rgb(g) * airglow, zmax, n)

# --------------------------------------------------------------- lightning
def flash_rate(top_km, land=True):
    """Flashes per minute from cloud-top height (Price & Rind 1992, as coded in public weather models; SECONDHAND)."""
    return 3.44e-5 * top_km**4.9 if land else 6.57e-6 * top_km**4.9
def strokes(t0, t1, rate_per_min, seed):
    """Flash times in [t0, t1) from hashed one-second slots: any interval can be asked for without the ones before it."""
    out = []
    for k in range(int(np.floor(t0)), int(np.ceil(t1))):
        r = np.random.default_rng([seed, k + 10**6]); out += [(k + u, r.integers(1 << 30)) for u in r.random(r.poisson(rate_per_min / 60))]
    return [q for q in out if t0 <= q[0] < t1]
def buried_light(dist_tr):
    """Mean radiance per watt from a point source in a loss-free cloud at transport optical distance dist_tr (diffusion, free space)."""
    return 3 / (4 * np.pi)**2 / np.maximum(dist_tr, .7)
def channel(seed, a, b, spread=.22, forks=1.):
    """A jagged path of short segments from a to b with side branches, by midpoint displacement."""
    rng = np.random.default_rng(seed); segs = []
    def go(p, q, lev, bright):
        if lev == 0: segs.append((*p, *q, bright)); return
        L = np.linalg.norm(q - p); m = .5 * (p + q) + rng.normal(0, spread * L * .42, 3) * np.array([1, 1, .5]); go(p, m, lev - 1, bright); go(m, q, lev - 1, bright)
        if rng.random() < .22 * forks and lev > 2 and bright > .05: e = m + (q - p) * rng.uniform(.5, .9) + rng.normal(0, .3 * L, 3); go(m, e, lev - 2, bright * .3)
    go(np.array(a, float), np.array(b, float), 8, 1.); return np.array(segs)
