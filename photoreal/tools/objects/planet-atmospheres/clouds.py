"""Cloud volumes near the camera: shape, light, march, and a path-traced truth in the same voxels.

Extinction (1/m) lives on a grid, as it would in the octree's bricks. A pixel's answer is a few grey numbers:
S (star light sent to the eye per unit star irradiance), B (sky light, per unit mean sky radiance), the opacity and
the mean distance and height of the light. Colour and air are applied afterwards from the tables of cheap.py.
path(): exact for the voxels up to noise, but for the droplets' forward peak within 12 degrees, which stays in the beam. march(): APPROXIMATE, a closed-form diffusion source fitted to path-traced slabs."""
import numpy as np
from numba import njit, prange
from weather import noise, fbm, _hash
from optics import mie, MU, THETA, hg, mean_mu

# ------------------------------------------------------------------- shape
@njit(cache=True, fastmath=True)
def worley(x, y, z, s, period=0):
    """1 at cell centres falling to 0: round billows."""
    i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); d = 9.
    for a in range(i - 1, i + 2):
        for b in range(j - 1, j + 2):
            for c in range(k - 1, k + 2):
                h = _hash(a % period if period else a, b % period if period else b, c, s); u = a + (h & 1023) / 1023. - x; v = b + ((h >> 10) & 1023) / 1023. - y; w = c + ((h >> 20) & 1023) / 1023. - z; d = min(d, u * u + v * v + w * w)
    return max(1 - np.sqrt(d), 0.)

@njit(cache=True, fastmath=True)
def pnoise(x, y, z, s, p):
    """Gradient noise periodic in x and y with integer period p, by blending."""
    fx = (x % p) / p; fy = (y % p) / p; X = x % p; Y = y % p; a = noise(X, Y, z, s) * (1 - fx) + noise(X - p, Y, z, s) * fx; b = noise(X, Y - p, z, s) * (1 - fx) + noise(X - p, Y - p, z, s) * fx
    return (a * (1 - fy) + b * fy) / np.sqrt((1 - 2 * fx * (1 - fx)) * (1 - 2 * fy * (1 - fy)))

@njit(cache=True, fastmath=True)
def billow(x, y, z, s, octaves, per):
    a = .5; v = 0.; t = 0.; f = 1.; p = per
    for o in range(octaves):
        v += a * worley(x * f, y * f, z * f, s + o, p); t += a; a *= .52; f *= 2; p *= 2
    return v / t

@njit(cache=True, fastmath=True)
def _st(a, b, x):
    x = min(max((x - a) / (b - a), 0.), 1.); return x * x * (3 - 2 * x)

# A convective cloud is bubbles on bubbles: each turret is a sphere, its surface carries smaller ones, and so on.
def bubbles(rng, x, y, base, width, height, lean=(0., 0.), levels=3, kids=(11, 9, 7), ratio=.50, keep=1.):
    """Spheres (x, y, z, r) of one cloud: a flat-based heap about `width` across and `height` tall, leaning with the wind."""
    out = []; n0 = max(3, int(round(4 + 5 * height / width))); top = height
    for i in range(n0):
        h = rng.random()**1.25 if i else .75; r = .30 * width * (1.15 - .62 * h) * rng.uniform(.75, 1.2); a = rng.uniform(0, 2 * np.pi); q = .5 * width * (1 - .70 * h) * np.sqrt(rng.random()) if i else 0.
        out.append((x + q * np.cos(a) + lean[0] * h * height, y + q * np.sin(a) + lean[1] * h * height, base + h * max(top - r, .1 * top) + .25 * r, r))
    layer = out[:]
    for l in range(1, levels):
        nxt = []
        for X, Y, Z, r in layer:
            for _ in range(kids[l - 1]):
                u = rng.uniform(-.25, 1.); a = rng.uniform(0, 2 * np.pi); s = np.sqrt(1 - u * u); q = r * ratio * rng.uniform(.6, 1.15); nxt.append((X + r * .92 * s * np.cos(a), Y + r * .92 * s * np.sin(a), Z + r * .92 * u, q))
        out += nxt; layer = nxt
    return out

@njit(parallel=True, cache=True, fastmath=True)
def _fill(D, S, dx, dz, periodic):
    """Depth inside the union of spheres (m, negative outside, within one cell reach)."""
    X, Y, Z = D.shape; nb = 64
    for block in prange(nb):                              # each thread owns a band of x
        lo, hi = block * X // nb, (block + 1) * X // nb
        for q in range(S.shape[0]):
            x, y, z, r = S[q]; R_ = r * 1.35 + 60
            for i0 in range(int(np.floor((x - R_) / dx)), int(np.ceil((x + R_) / dx)) + 1):
                i = i0 % X if periodic else i0
                if i < lo or i >= hi: continue
                ax = (i0 + .5) * dx - x
                for j0 in range(int(np.floor((y - R_) / dx)), int(np.ceil((y + R_) / dx)) + 1):
                    j = j0 % Y if periodic else j0
                    if j < 0 or j >= Y: continue
                    ay = (j0 + .5) * dx - y; h2 = ax * ax + ay * ay
                    if h2 > R_ * R_: continue
                    for k in range(max(int((z - R_) / dz), 0), min(int((z + R_) / dz) + 2, Z)):
                        az = (k + .5) * dz - z; v = r - np.sqrt(h2 + az * az)
                        if v > D[i, j, k]: D[i, j, k] = v

@njit(parallel=True, cache=True, fastmath=True)
def _solidify(D, dx, dz, base, ext, rough, soft, seed, base_var):
    """Depth to extinction: roughen with billows, soften, cut the base flat, thin toward the base as droplets are fewer there."""
    X, Y, Z = D.shape; out = np.zeros_like(D)
    for i in prange(X):
        for j in range(Y):
            bz = base + base_var * noise(i * dx / 900., j * dx / 900., .5, seed + 3)
            for k in range(Z):
                v = D[i, j, k]
                if v < -rough * 1.2: continue
                x, y, z = i * dx, j * dx, (k + .5) * dz; b = 0.; a = 1.; f = 1 / (6. * rough)
                for o in range(3): b += a * (.62 - 1.45 * abs(noise(x * f, y * f, z * f, seed + 20 + o)) / 1.6); a *= .55; f *= 2.1
                v += rough * b * .75; h = z - bz; out[i, j, k] = ext * _st(-.25 * soft, soft, v) * _st(-.5 * dz, 1.2 * dz + 30, h) * (.55 + .45 * min(max(h, 0.) / 900., 1.))
    return out

def cumulus(n=320, nz=70, dx=40., dz=40., clouds=34, base=800., size=1500., height=1100., seed=3, ext=.06, wind=(.25, .1), rough=55., soft=70., towers=0.):
    """A periodic field. Sizes follow the observed steep law, number per size falling as size^-1.7 (PRIOR); height grows with width."""
    rng = np.random.default_rng(seed); L = n * dx; S = []; centres = rng.uniform(0, L, (max(3, clouds // 9), 2))
    for i in range(clouds):
        w = size * (1 - rng.random() * .965)**(1 / -1.7) * .33; w = min(w, 2.6 * size); h = height * (w / size)**.8 * rng.uniform(.7, 1.3) * (1 + towers * (rng.random() < .25)); c = centres[i % len(centres)] + rng.normal(0, .11 * L, 2)
        S += bubbles(rng, c[0], c[1], base, w, min(h, nz * dz - base - 200), wind, 3 if w > 500 else 2)
    D = np.full((n, n, nz), -1e3, np.float32); _fill(D, np.array(S), dx, dz, True); return _solidify(D, dx, dz, base, ext, rough, soft, seed, 30.)

def storm(n=560, nz=100, dx=150., dz=150., seed=4, ext=.05):
    """One mature thunderstorm: a main shaft of turrets, a flank of younger towers, an overshooting top and an anvil downwind (+x)."""
    rng = np.random.default_rng(seed); L = n * dx; cx, cy = .36 * L, .5 * L; S = bubbles(rng, cx, cy, 1000., 12500., 9800., (.20, 0.), 3, (22, 12, 8), .42) + bubbles(rng, cx + 1500, cy, 7000., 7500., 6600., (.2, 0.), 3, (18, 12, 8), .42)
    for i in range(9): a = -2.9 + .33 * i; w = rng.uniform(3000, 6000); S += bubbles(rng, cx + 9500 * np.cos(a) * rng.uniform(.8, 1.4), cy + 9500 * np.sin(a) * rng.uniform(.8, 1.4), 1000., w, w * rng.uniform(.9, 1.7), (.15, 0.), 3, (14, 10, 7), .45)
    for i in range(70): S += bubbles(rng, rng.uniform(0, L), rng.uniform(0, L), 1000., rng.uniform(700, 2600), rng.uniform(500, 1900), (.15, 0.), 2)
    D = np.full((n, n, nz), -1e4, np.float32); _fill(D, np.array(S), dx, dz, False); e = _solidify(D, dx, dz, 1000., ext, 230., 260., seed, 60.); return _anvil(e, dx, dz, cx, cy, seed, ext)

@njit(parallel=True, cache=True, fastmath=True)
def _anvil(e, dx, dz, cx, cy, seed, ext):
    X, Y, Z = e.shape
    for i in prange(X):
        for j in range(Y):
            x, y = (i + .5) * dx - cx - 2600., (j + .5) * dx - cy; w1 = fbm(x / 1.1e4, y / 9e3, 3.1, seed, 4); a = x / (39000. if x > 0 else 14000.); b = y / (15500. + .16 * max(x, 0.)); r = np.sqrt(a * a + b * b) * (1 + .13 * w1); th = 1500. * max(1 - r, 0.)**.5 + 120.; top = 12100. + 90. * w1
            for k in range(Z):
                z = (k + .5) * dz
                if r < 1.25 and z > 7000:
                    fib = fbm(x / 9000., y / 1300., z / 1700., seed + 31, 5); u = (top - z) / (2 * th); mam = .22 * abs(noise(x / 1500., y / 1500., 2.2, seed + 8)) * _st(.9, .2, r) if u > .5 else 0.
                    v = _st(-.02, .10, u) * _st(1.05 + mam, .72 + mam, u) * _st(1.12, .55, r + .20 * fib); e[i, j, k] = max(e[i, j, k], ext * .20 * v * (.55 + .45 * _st(-1.2, 1., fib)))
                if z < 1500:
                    rr = np.sqrt((x - 500.)**2 + y * y) * (1 + .12 * w1); e[i, j, k] = max(e[i, j, k], .0010 * _st(6500., 3200., rr))
            # above the freezing level the tower is ice: fewer, larger particles
            for k in range(Z):
                z = (k + .5) * dz
                if z > 7000: e[i, j, k] *= max(.5, 1 - (z - 7000.) / 9000.) if e[i, j, k] > ext * .3 else 1.
    return e

# ----------------------------------------------------------------- volumes
class Volume:
    """ext[nx, ny, nz] with its corner at (x0, y0, z0) m above a sphere of radius R; x and y repeat if periodic."""
    def __init__(self, ext, dx, dz, x0=0., y0=0., z0=0., periodic=False, R=6.371e6):
        self.e = ext.astype(np.float32); self.g = np.array([dx, dz, x0, y0, z0, float(periodic), R, float(ext.max())])
        b = 8; n = [int(np.ceil(s / b)) for s in ext.shape]; self.m = _majorant(self.e, b, n[0], n[1], n[2], periodic)
    def light(self, s, both=False):
        """Optical depth toward the star at every voxel; with both, also onward from the star to the ground."""
        s = np.asarray(s, float); a = _shadow(self.e, self.g, s, 1.); return (a, _shadow(self.e, self.g, s, -1.)) if both else a

@njit(cache=True, parallel=True)
def _majorant(e, b, nx, ny, nz, per):
    m = np.zeros((nx, ny, nz), np.float32); X, Y, Z = e.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                v = 0.
                for a in range(i * b - 1, i * b + b + 1):
                    for c in range(j * b - 1, j * b + b + 1):
                        if not per and (a < 0 or c < 0 or a >= X or c >= Y): continue
                        for d in range(max(k * b - 1, 0), min(k * b + b + 1, Z)): v = max(v, e[a % X, c % Y, d])
                m[i, j, k] = v
    return m

@njit(cache=True, fastmath=True)
def _at(e, g, x, y, z):
    """Trilinear read at local coordinates (z is height above the ground)."""
    u = (x - g[2]) / g[0] - .5; v = (y - g[3]) / g[0] - .5; w = (z - g[4]) / g[1] - .5; X, Y, Z = e.shape
    if w < -.5 or w > Z - .5: return 0.
    i, j = int(np.floor(u)), int(np.floor(v)); k = min(max(int(np.floor(w)), 0), Z - 2); a, b, c = u - i, v - j, min(max(w - k, 0.), 1.)
    if g[5] > 0: i0, i1, j0, j1 = i % X, (i + 1) % X, j % Y, (j + 1) % Y
    else:
        if i < 0 or j < 0 or i >= X - 1 or j >= Y - 1: return 0.
        i0, i1, j0, j1 = i, i + 1, j, j + 1
    return ((e[i0, j0, k] * (1 - a) + e[i1, j0, k] * a) * (1 - b) + (e[i0, j1, k] * (1 - a) + e[i1, j1, k] * a) * b) * (1 - c) + ((e[i0, j0, k + 1] * (1 - a) + e[i1, j0, k + 1] * a) * (1 - b) + (e[i0, j1, k + 1] * (1 - a) + e[i1, j1, k + 1] * a) * b) * c

@njit(parallel=True, cache=True, fastmath=True)
def _shadow(e, g, s, way):
    X, Y, Z = e.shape; T = np.zeros_like(e); dz = g[1]; top = g[4] + Z * dz
    s = np.array([s[0], s[1], max(s[2], .02)])
    for i in prange(X):
        for j in range(Y):
            for k in range(Z):
                x, y, z = g[2] + (i + .5) * g[0], g[3] + (j + .5) * g[0], g[4] + (k + .5) * dz; h = .5 * min(dz / s[2], g[0]); t = h * .5; tau = 0.
                while t < 6e4 and tau < 60:
                    zz = z + way * s[2] * t
                    if zz > top or zz < g[4]: break
                    tau += _at(e, g, x + way * s[0] * t, y + way * s[1] * t, zz) * h * 1.; h = min(h * 1.12, 2.5 * g[0]); t += h
                T[i, j, k] = tau
    return T

# ------------------------------------------------------------ droplet phase
def blunt(P, deg=12.):
    """Cut the forward peak: returns the share removed and the rest renormalised. Used by the path tracer against rare bright samples."""
    Q = np.minimum(P, np.interp(np.radians(deg), THETA, P)); f = 1 + np.trapezoid(Q, MU) / 2; return f, Q / (1 - f)
def droplet_phase(r=10., lam=.55):
    P = mie(lam, r, .1, 1.333, 0.)[3]; return P / (-np.trapezoid(P, MU) / 2)

# ------------------------------------------------------------------- truth
@njit(cache=True, fastmath=True)
def _place(x, y, z, R):
    """Flat coordinates to distance along the curved ground (x, y) and height."""
    r2 = x * x + y * y
    if r2 < 1e8: return x, y, z + r2 / (2 * R)
    r = np.sqrt(r2); f = R * np.arctan2(r, R + z) / r; return x * f, y * f, np.sqrt((R + z)**2 + r2) - R

@njit(cache=True, fastmath=True)
def _sample_track(e, m, g, x, y, z, dx, dy, dz, tmax, detail):
    """Woodcock tracking to the next real event; returns distance or -1."""
    t = 0.; b = 8; X, Y, Z = m.shape; cell = b * min(g[0], g[1]); top = g[4] + e.shape[2] * g[1]
    while t < tmax:
        px, py, h = _place(x + dx * t, y + dy * t, z + dz * t, g[6])
        if h < 0: return -1.
        if h > top:
            if dz >= 0 and px * dx + py * dy >= 0: return -1.
            t += max(cell, (h - top) * .9); continue
        i = int(np.floor((px - g[2]) / g[0] / b)); j = int(np.floor((py - g[3]) / g[0] / b)); k = int((h - g[4]) / g[1] / b)
        if g[5] > 0: i %= X; j %= Y
        M = m[i, j, k] if (0 <= i < X and 0 <= j < Y and 0 <= k < Z) else 0.
        if M <= 0: t += cell * .5; continue
        q = -np.log(1 - np.random.random()) / M
        if q > cell * .5: t += cell * .5; continue
        t += q; px, py, h = _place(x + dx * t, y + dy * t, z + dz * t, g[6])
        # the majorant block may have changed within the half cell; blocks overlap by one voxel, the bias is far below the noise
        if np.random.random() * M < _at(e, g, px, py, h): return t
    return -1.

@njit(parallel=True, cache=True)
def _path(e, m, T, g, P, cdf, o, d, s, spp, A, tmax, seed):
    n = d.shape[0]; out = np.zeros((n, 5), np.float32)
    for q in prange(n):
        np.random.seed(seed + q); S = B = al = dist = hh = 0.
        for _ in range(spp):
            x, y, z = o[q]; a, b, c = d[q]; w = 1.; first = True
            for it in range(600):
                t = _sample_track(e, m, g, x, y, z, a, b, c, tmax, 0.)
                if t < 0:
                    if first: break
                    # escaped: sky above, ground below
                    if c > -.01: B += w; break
                    f = z / -c; x += a * f; y += b * f; z = 0.; mu = s[2]; S += w * A / np.pi * mu * np.exp(-_at(T, g, x, y, g[4] + .5 * g[1])); w *= A
                    if w < .05: break
                    r = np.sqrt(np.random.random()); ph = 2 * np.pi * np.random.random(); a, b, c = r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - r * r); z = 1.; continue
                x += a * t; y += b * t; z += c * t; px, py, h = _place(x, y, z, g[6])
                if first: al += 1; dist += t; hh += h; first = False
                cs = min(max(a * s[0] + b * s[1] + c * s[2], -1.), 1.); th = np.arccos(cs); i = min(max(np.searchsorted(THETA, th) - 1, 0), THETA.size - 2); f = (th - THETA[i]) / (THETA[i + 1] - THETA[i])
                pv = P[i] * (1 - f) + P[i + 1] * f
                if it > 0: pv = min(pv, 30.)                      # clamp fireflies after the first event; loses under 1 %
                S += w * pv / (4 * np.pi) * np.exp(-_at(T, g, px, py, h))
                u = np.random.random(); i = min(max(np.searchsorted(cdf, u) - 1, 0), THETA.size - 2); f = (u - cdf[i]) / max(cdf[i + 1] - cdf[i], 1e-30); cm = MU[i] + f * (MU[i + 1] - MU[i]); sm = np.sqrt(max(1 - cm * cm, 0.)); ph = 2 * np.pi * np.random.random()
                if abs(c) < .95: l = np.sqrt(a * a + b * b); ux, uy, uz = -b / l, a / l, 0.
                else: l = np.sqrt(b * b + c * c); ux, uy, uz = 0., -c / l, b / l
                vx, vy, vz = b * uz - c * uy, c * ux - a * uz, a * uy - b * ux; cp, sp = sm * np.cos(ph), sm * np.sin(ph); a, b, c = cm * a + cp * ux + sp * vx, cm * b + cp * uy + sp * vy, cm * c + cp * uz + sp * vz
                l = 1 / np.sqrt(a * a + b * b + c * c); a *= l; b *= l; c *= l
        k = max(al, 1.); out[q] = (S / spp, B / spp, al / spp, dist / k, hh / k)
    return out

def path(vol, o, d, s, spp=32, albedo=.1, tmax=3e5, seed=1, T=None):
    f, P = blunt(droplet_phase()); e, T = vol.e * (1 - f), None if T is None else T * (1 - f); c = np.concatenate([[0], np.cumsum(.5 * (P[1:] + P[:-1]) * -np.diff(MU))]); T = vol.light(s) * (1 - f) if T is None else T
    d = np.ascontiguousarray(d.reshape(-1, 3), float); return _path(e, vol.m * (1 - f), T, vol.g, P, c / c[-1], np.ascontiguousarray(np.broadcast_to(o, d.shape), float), d, np.asarray(s, float), spp, albedo, tmax, seed)

# ------------------------------------------------------------------- cheap
# Three parts, all from two stored depths: toward the star and onward from the star. Fitted to path-traced slabs.
#   sharp   true phase function, most of the forward peak left in the beam
#   middle  a forward lobe fading at a depth between the other two
#   diffuse the closed-form diffusion solution of a slab, plus its isotropic-ish first event, in transport depth
FIT = np.array([.738, .841, .996, .481, .674, .064, .970, 1.177])     # peak kept, g for transport, first-event weight and g, sharp weight, middle weight and g, diffuse gain: from fit_clouds.py
SIDE = (.95, .30, .05, .15)                                            # slant cosine for walls facing a low star, and deep inside where light leaks out sideways; the albedo of what lies below and around; leakage of deep light through the sides of heaped cloud (0 for flat decks). Set against path()
AMB = np.array([.55, .10, .12])                                # sky light: open value, screening per depth, floor from sides and ground
@njit(cache=True, fastmath=True)
def hgp(mu, g): return (1 - g * g) / (1 + g * g - 2 * g * mu)**1.5

@njit(cache=True, fastmath=True)
def diffuse(t, T, mu0):
    """4 pi / 3 x mean scattered radiance at transport depth t of a slab T thick, star irradiance 1 at cosine mu0 (Eddington, no loss)."""
    e = np.exp(-T / mu0); B = -mu0 * (mu0 * (1 - e) + 2 / 3 * (1 + e)) / (T + 4 / 3); A = mu0 * mu0 + 2 / 3 * (B + mu0); return max(A + B * t - mu0 * mu0 * np.exp(-t / mu0), 0.)

@njit(cache=True, fastmath=True)
def sources(cs, P0, fit):
    return fit[4] * P0 / (4 * np.pi), fit[5] * hgp(cs, fit[6]) / (4 * np.pi), fit[2] * hgp(cs, fit[3]) / (4 * np.pi)

@njit(parallel=True, cache=True, fastmath=True)
def _march(e, m, T, T2, g, P0, o, d, s, fit, amb, tmax, step, near_detail, seed, side):
    n = d.shape[0]; out = np.zeros((n, 5), np.float32); X, Y, Z = m.shape; top = g[4] + e.shape[2] * g[1]; b8 = 8 * min(g[0], g[1]); q0 = 1 - fit[0]; q2 = 1 - fit[1]; q1 = np.sqrt(q0 * q2)
    for q in prange(n):
        x, y, z = o[q]; a, b, c = d[q]; cs = min(max(a * s[0] + b * s[1] + c * s[2], -1.), 1.); th = np.arccos(cs); i = min(max(np.searchsorted(THETA, th) - 1, 0), THETA.size - 2); f = (th - THETA[i]) / (THETA[i + 1] - THETA[i])
        s0, s1, s2 = sources(cs, P0[i] * (1 - f) + P0[i + 1] * f, fit); S = B = 0.; Tr = 1.; dist = hh = wt = 0.; h0 = _hash(q, seed, 7, 3) / 4294967296.; v0 = g[7]; reach = 225 * g[0]; t = h0 * step * .5; tau = 0.; tail = 0.
        while t < tmax and tau * q2 < 7:
            px, py, h = _place(x + a * t, y + b * t, z + c * t, g[6])
            if h < 0: break
            if h > top:
                if c + (px * a + py * b) / g[6] >= 0: break
                t += max(b8 * .5, (h - top) * .9); continue
            i = int(np.floor((px - g[2]) / g[0] / 8)); j = int(np.floor((py - g[3]) / g[0] / 8)); k = int((h - g[4]) / g[1] / 8)
            if g[5] > 0: i %= X; j %= Y
            if not (0 <= i < X and 0 <= j < Y and 0 <= k < Z) or m[i, j, k] <= 0: t += b8 * .5; continue
            st = max(step, t * .0012) * (1 + min(tau * .08, 3.)); v = _at(e, g, px, py, h)
            if v > 0 and near_detail > 0 and t < reach:              # billows finer than the voxels eat into the soft edge
                f = near_detail * (1 - (t / reach)**2); r = 0.; am = .5; fr = 1 / (3.2 * g[0]); mx = max(v0, 1e-9)
                for k in range(4 if t < reach / 3 else 3): r += am * abs(noise(px * fr, py * fr, h * fr, 91 + k)); am *= .55; fr *= 2.2
                q9 = min(v / mx, 1.); r = f * min(r * .8, 1.) * (1 - q9 * q9); v = mx * max(q9 - r, 0.) / (1 - .35 * f) if q9 < 1 else v; v = min(v, mx)
            if v > 0:
                D = v * st; Ts = _at(T, g, px, py, h); Tb = _at(T2, g, px, py, h); m0 = max(s[2], side[1] + (side[0] - side[1]) * np.exp(-Ts * q2)); e0, e1, e2 = np.exp(-q0 * tau), np.exp(-q1 * tau), np.exp(-q2 * tau)
                w0, w1, w2 = e0 * (1 - np.exp(-q0 * D)) / q0, e1 * (1 - np.exp(-q1 * D)) / q1, e2 * (1 - np.exp(-q2 * D)) / q2
                S += w0 * s0 * np.exp(-q0 * Ts) + w1 * s1 * np.exp(-q1 * Ts) + w2 * q2 * (s2 * np.exp(-q2 * Ts) + fit[7] / (1 + side[3] * Ts * q2) * 3 / (4 * np.pi) * diffuse(Ts * m0 * q2, (Ts + Tb) * m0 * q2, m0))
                f = Tr * (1 - np.exp(-D)); S += f * side[2] * max(s[2], 0.) / (2 * np.pi) / (1 + amb[1] * Tb * max(s[2], .15)); B += f * (amb[0] / (1 + amb[1] * Ts * max(s[2], .15)) + amb[2]); wt += f; dist += f * t; hh += f * h; Tr *= np.exp(-D); tau += D
            t += st
        wt = max(wt, 1e-9); out[q] = (S, B, 1 - Tr, dist / wt, hh / wt)
    return out

def march(vol, o, d, s, step=None, tmax=3e6, light=None, near_detail=0., seed=0, fit=FIT, amb=AMB, side=SIDE):
    T, T2 = light or vol.light(s, True); d = np.ascontiguousarray(d.reshape(-1, 3), float)
    return _march(vol.e, vol.m, T, T2, vol.g, droplet_phase(), np.ascontiguousarray(np.broadcast_to(o, d.shape), float), d, np.asarray(s, float), fit, amb, tmax, step or .7 * min(vol.g[0], vol.g[1]), near_detail, seed, np.asarray(side, float))

def slab(tau, mu0, mu, dphi, up, fit=FIT, n=400):
    """The same light in a plane slab: radiance x pi / irradiance, leaving the top (up) or the base."""
    cs = (-mu if up else mu) * mu0 + np.sqrt((1 - mu**2) * (1 - mu0**2)) * np.cos(dphi); s = (np.arange(n + 1)) / n; t = tau * s * s * (3 - 2 * s); w = np.diff(t) / mu; t = .5 * (t[1:] + t[:-1]); v = (t if up else tau - t) / mu
    s0, s1, s2 = sources(cs, np.interp(np.arccos(np.clip(cs, -1, 1)), THETA, droplet_phase()), fit); q0, q2 = 1 - fit[0], 1 - fit[1]; q1 = np.sqrt(q0 * q2); J = np.array([diffuse(x * q2, tau * q2, mu0) for x in t])
    return np.pi / mu0 * np.sum(w * (s0 * np.exp(-q0 * (t / mu0 + v)) + s1 * np.exp(-q1 * (t / mu0 + v)) + q2 * np.exp(-q2 * v) * (s2 * np.exp(-q2 * t / mu0) + fit[7] * 3 / (4 * np.pi) * J)))

@njit(parallel=True, cache=True)
def _read(T, g, x, y, z):
    out = np.empty(x.size, np.float32)
    for i in prange(x.size): out[i] = _at(T, g, x[i], y[i], z[i])
    return out
def sample(vol, T, x, y, z): return _read(T, vol.g, np.asarray(x, float), np.asarray(y, float), np.asarray(z, float))
