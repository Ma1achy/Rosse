"""Planetary magnetic fields from a body record. Lengths in planet radii, fields in nanotesla unless named.
EXACT: spherical-harmonic field and its line through a point. APPROXIMATE: strength from dynamo scaling, shape from the seed,
the magnetopause (one image dipole)."""
import numpy as np
from numba import njit, prange

MU0 = 4e-7 * np.pi
LSUN, MSUN, RSUN, MEARTH, REARTH, RJUP, MJUP = 3.828e26, 1.989e30, 6.957e8, 5.972e24, 6.371e6, 7.1492e7, 1.898e27

# ---------------------------------------------------------------- strength
def rock_dynamo(core_radius, core_density, heat_flux, spin_period, factor=.35, c=.63, cmb_ratio=3.5):
    """RMS field at the core's top (T) from the convected heat flux (W/m^2) (Christensen et al. 2009), and whether a dipole leads.
    The dipole share is `factor` (OURS, set by Earth). The spin test compares convective speed with spin (local Rossby number)."""
    if heat_flux <= 0 or core_radius <= 0: return 0., False
    B = np.sqrt(2 * MU0 * c * core_density**(1 / 3) * heat_flux**(2 / 3)) / cmb_ratio
    u = 5e-4 * (heat_flux / .03)**.4 * (spin_period / 86400.)**.2                     # m/s, mixing-length, set to Earth's core drift
    ro = u * spin_period / (2 * np.pi * core_radius) / 2e-6                            # 1 = Earth
    return B, bool(ro < 20.)
def giant_dynamo(mass, luminosity, radius):
    """Field at the dynamo's top in T for gas giants and brown dwarfs (Reiners & Christensen 2010). SI in."""
    return .48 * (mass / MSUN * (luminosity / LSUN)**2 / (radius / RSUN)**7)**(1 / 6)

def seeded_gauss(rec, nmax=3):
    """Gauss coefficients (nT, at the surface) for a body record: strength by scaling, tilt, offset and high poles by seed.
    rec keys: kind 'rock'|'giant'|'ice', radius m, mass kg, core (fraction of radius), core_density, core_flux W/m^2, spin s, luminosity W, lid (stable
    layer, fraction of radius), seed."""
    rng = np.random.default_rng([rec['seed'], 77]); R = rec['radius']; core = rec.get('core', .5); g = np.zeros((nmax + 1, nmax + 1)); h = g.copy()
    if rec['kind'] == 'rock':
        B, dip = rock_dynamo(core * R, rec.get('core_density', 1.1e4), rec.get('core_flux', 0.), rec['spin'])
    elif rec['kind'] == 'giant':
        B, dip = giant_dynamo(rec['mass'], rec['luminosity'], R) * 1.0, True; core = rec.get('core', .85)
    else:
        B, dip = giant_dynamo(rec['mass'], rec['luminosity'], R) * .3, False; core = rec.get('core', .7)       # thin shells: many poles, any tilt; .3 OURS, set by Uranus and Neptune
    if B == 0: return g, h
    dip_share = .55 if dip else .25; lid = rec.get('lid', 0.)
    tilt = np.radians(abs(rng.normal(0, 9))) if dip else np.arccos(rng.uniform(-1, 1)); lon = rng.uniform(0, 2 * np.pi); sgn = rng.choice([-1, 1])
    for n in range(1, nmax + 1):
        share = dip_share if n == 1 else (1 - dip_share**2)**.5 * .75**(n - 2) / 1.6
        rms = B * share * core**(n + 2) * np.exp(-n * lid * 6)                         # a stable layer filters fast-changing, small poles
        if n == 1: v = np.array([np.cos(tilt), np.sin(tilt) * np.cos(lon), np.sin(tilt) * np.sin(lon)]) * sgn
        else:
            v = rng.normal(size=2 * n + 1); v /= np.linalg.norm(v)
        v = v * rms / np.sqrt(n + 1) * 1e9; g[n, 0] = v[0]
        for m in range(1, n + 1): g[n, m], h[n, m] = v[2 * m - 1], v[2 * m]
    return g, h

# ---------------------------------------------------------------- presets (measured; sources in the review)
def _gh(rows, nmax=4):
    g = np.zeros((nmax + 1, nmax + 1)); h = g.copy()
    for n, m, a, b in rows: g[n, m], h[n, m] = a, b
    return g, h
PRESETS = {
 'earth': _gh([(1,0,-29376.2,0),(1,1,-1413.8,4523.),(2,0,-2554.5,0),(2,1,2947.2,-3142.5),(2,2,1666.2,-846.6),(3,0,1374.2,0),(3,1,-2410.6,-52.),(3,2,1251.5,236.4),(3,3,465.5,-541.1),
               (4,0,897.,0),(4,1,801.8,281.3),(4,2,56.6,-126.),(4,3,-283.4,217.4),(4,4,22.5,-374.5)]),                                                            # IGRF-13, 2025, READ
 'mercury': _gh([(1,0,-190,0),(2,0,-74.6,0),(3,0,-22.,0)]),
 'jupiter': _gh([(1,0,410244.7,0),(1,1,-71498.3,21330.5),(2,0,11670.4,0),(2,1,-56835.8,-42027.3),(2,2,48689.5,19353.2),(3,0,4018.6,0),(3,1,-37791.1,-32957.3),(3,2,15926.3,42084.5),(3,3,-2710.5,-27544.2)]),  # JRM09 to n=3
 'saturn': _gh([(1,0,21141,0),(2,0,1583,0),(3,0,2262,0)]),
 'uranus': _gh([(1,0,11893,0),(1,1,11579,-15684),(2,0,-6030,0),(2,1,-12587,6116),(2,2,196,4759),(3,0,2705,0),(3,1,1188,-7095),(3,2,-4808,-1616),(3,3,-2412,-2608)]),   # Q3
 'neptune': _gh([(1,0,9732,0),(1,1,3220,-9889),(2,0,7448,0),(2,1,664,11230),(2,2,4499,-70),(3,0,-6592,0),(3,1,4098,-3669),(3,2,-3581,1791),(3,3,484,-770)]),         # O8
 'ganymede': _gh([(1,0,-716.8,0),(1,1,49.3,22.3)]),
 'venus': _gh([]), 'mars': _gh([]),
}
def tilt(g, h):
    """Angle between dipole and spin axes, degrees, folded to 0-90."""
    d = np.array([g[1, 1], h[1, 1], g[1, 0]]); n = np.linalg.norm(d); return 0. if n == 0 else float(np.degrees(np.arccos(abs(d[2]) / n)))
def dipole(g, h):
    """Dipole vector (nT R^3); field at x is (3 (d.x)x - d r^2)/r^5."""
    return np.array([g[1, 1], h[1, 1], g[1, 0]], float)
def offset(g, h):
    """Eccentric dipole centre (radii): the classic Bartels expression."""
    g0, g1, h1 = g[1, 0], g[1, 1], h[1, 1]; B2 = g0**2 + g1**2 + h1**2
    if B2 == 0: return np.zeros(3)
    s3 = 3**.5; L0 = 2*g0*g[2,0] + s3*(g1*g[2,1] + h1*h[2,1]); L1 = -g1*g[2,0] + s3*(g0*g[2,1] + g1*g[2,2] + h1*h[2,2]); L2 = -h1*g[2,0] + s3*(g0*h[2,1] - h1*g[2,2] + g1*h[2,2])
    E = (L0*g0 + L1*g1 + L2*h1) / (4*B2); return np.array([L1 - g1*E, L2 - h1*E, L0 - g0*E]) / (3*B2)

def crust(seed, n=260, depth=.03, strength=2.2e4, spots=5):
    """Buried dipoles for a world whose dynamo died: rows x,y,z,mx,my,mz (radii, nT R^3). Strong in one hemisphere, striped, as Mars's south.
    strength is the largest surface field in nT near a source."""
    rng = np.random.default_rng([seed, 5]); hub = np.array([.1, -.45, -.75]) + rng.normal(0, .1, 3); hub /= np.linalg.norm(hub); out = []
    ax = np.cross(hub, [0, 0, 1.]); ax /= np.linalg.norm(ax); up = np.cross(ax, hub)
    while len(out) < n:
        a, b = rng.normal(0, .55), rng.normal(0, .38); p = hub + a * ax + b * up; p /= np.linalg.norm(p); s = np.sin(b * 22 + .8 * np.sin(a * 3)); w = np.exp(-a * a / .5 - b * b / .25) * rng.lognormal(-.9, .7)
        m = (p * s + .35 * rng.normal(size=3)) * w * strength * depth**3 / 2; out.append([*(p * (1 - depth)), *m])
    return np.array(out)

# ---------------------------------------------------------------- the shared read
@njit(cache=True, fastmath=True)
def b_at(x, y, z, g, h, cr, img):
    """Field (nT) at a point in the body frame. g, h: Gauss coefficients; cr: crustal dipoles; img = uniform outer field + (0) from the wind.
    Uses solid harmonics by recursion: no poles, no trigonometry. Cost about 45 operations per (n, m) pair."""
    N = g.shape[0] - 1; r2 = x*x + y*y + z*z; ir2 = 1 / r2; ir = ir2**.5; bx, by, bz = img[0], img[1], img[2]
    # V, W unnormalised (Cunningham); Schmidt factor applied on the fly
    V = np.zeros((N + 3, N + 3)); W = np.zeros((N + 3, N + 3)); V[0, 0] = ir
    for m in range(0, N + 2):
        if m > 0: V[m, m] = (2*m - 1) * ir2 * (x*V[m-1, m-1] - y*W[m-1, m-1]); W[m, m] = (2*m - 1) * ir2 * (x*W[m-1, m-1] + y*V[m-1, m-1])
        for n in range(m + 1, N + 2):
            a = (2*n - 1) * z * ir2; V[n, m] = a * V[n-1, m]; W[n, m] = a * W[n-1, m]
            if n > m + 1: q = (n + m - 1) * ir2; V[n, m] -= q * V[n-2, m]; W[n, m] -= q * W[n-2, m]
            V[n, m] /= (n - m); W[n, m] /= (n - m)
    for n in range(1, N + 1):
        for m in range(0, n + 1):
            G, HH = g[n, m], h[n, m]
            if G == 0 and HH == 0: continue
            s = 1.
            if m > 0:
                s = 2.
                for k in range(n - m + 1, n + m + 1): s /= k
                s = s**.5
            G *= s; HH *= s
            if m == 0: bx += G * V[n+1, 1]; by += G * W[n+1, 1]
            else:
                f = (n - m + 2) * (n - m + 1)
                bx += .5 * (G*V[n+1, m+1] + HH*W[n+1, m+1] - f * (G*V[n+1, m-1] + HH*W[n+1, m-1]))
                by += .5 * (G*W[n+1, m+1] - HH*V[n+1, m+1] + f * (G*W[n+1, m-1] - HH*V[n+1, m-1]))
            bz += (n - m + 1) * (G*V[n+1, m] + HH*W[n+1, m])
    for i in range(cr.shape[0]):
        a, b, c = x - cr[i, 0], y - cr[i, 1], z - cr[i, 2]; q = a*a + b*b + c*c; iq = 1 / q; i5 = iq * iq * iq**.5; md = 3 * (a*cr[i, 3] + b*cr[i, 4] + c*cr[i, 5])
        bx += (md*a - cr[i, 3]*q) * i5; by += (md*b - cr[i, 4]*q) * i5; bz += (md*c - cr[i, 5]*q) * i5
    return bx, by, bz

NOCR = np.zeros((0, 6)); NOIMG = np.zeros(3)
@njit(cache=True, fastmath=True)
def trace(x, y, z, g, h, cr, img, sgn, rstop, rmax, eps, nmax, out):
    """Follow the line from a point until r < rstop or r > rmax (midpoint steps of eps x r). Returns points used, end, largest radius."""
    top = 0.; k = 0
    for k in range(nmax):
        r = (x*x + y*y + z*z)**.5; top = max(top, r)
        if k < out.shape[0]: out[k, 0], out[k, 1], out[k, 2] = x, y, z
        if (r < rstop and k > 2) or r > rmax: break
        s = sgn * eps * r * min(1., .15 + 3 * (r - rstop) / r + (.0 if cr.shape[0] else .85))
        a, b, c = b_at(x, y, z, g, h, cr, img); q = s / ((a*a + b*b + c*c)**.5 + 1e-30); u, v, w = x + .5*q*a, y + .5*q*b, z + .5*q*c
        a, b, c = b_at(u, v, w, g, h, cr, img); q = s / ((a*a + b*b + c*c)**.5 + 1e-30); x += q*a; y += q*b; z += q*c
    return k, x, y, z, top

@njit(cache=True, parallel=True, fastmath=True)
def reach(P, g, h, cr, img, rstop, rmax, eps=.02, nmax=3000):
    """For each foot point: the largest radius its field line reaches going outward (rmax if it leaves)."""
    out = np.empty(P.shape[0])
    for i in prange(P.shape[0]):
        x, y, z = P[i]; a, b, c = b_at(x, y, z, g, h, cr, img); s = 1. if a*x + b*y + c*z > 0 else -1.
        out[i] = trace(x, y, z, g, h, cr, img, s, rstop, rmax, eps, nmax, np.zeros((0, 3)))[4]
    return out
def line(p, g, h, cr=NOCR, img=NOIMG, rstop=1., rmax=30., eps=.01, n=6000):
    b = np.array(b_at(*p, g, h, cr, img)); s = 1. if b @ p > 0 else -1.; out = np.zeros((n, 3)); k = trace(*map(float, p), g, h, cr, img, s, rstop, rmax, eps, n, out)[0]; return out[:k + 1]
@njit(cache=True, parallel=True)
def b_many(P, g, h, cr, img):
    out = np.empty(P.shape)
    for i in prange(P.shape[0]): out[i, 0], out[i, 1], out[i, 2] = b_at(P[i, 0], P[i, 1], P[i, 2], g, h, cr, img)
    return out
