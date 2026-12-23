"""The reference: spectral Monte Carlo light transport in spherical shells.

EXACT up to noise for constant-property shells: scalar (unpolarised) transport, all orders of scattering, true phase
functions, curved geometry, Lambert ground. Refraction is separate (refract.py). Backward paths with a shadow ray
to the star at each event; the star is a point. Distances in metres from the planet's centre."""
import numpy as np
from numba import njit, prange
from optics import THETA, MU
from worlds import layers

@njit(cache=True)
def shell(r, x):
    k = np.searchsorted(r, x) - 1
    return min(max(k, 0), r.size - 2)

@njit(cache=True)
def step(r, k, R, m):
    """From radius R in shell k with direction cosine m: distance to the next face, and which way (+1, -1)."""
    b2 = R * R * (1 - m * m)
    if m < 0 and r[k]**2 > b2:
        return max(-R * m - np.sqrt(r[k]**2 - b2), 0.), -1
    return max(-R * m + np.sqrt(max(r[k + 1]**2 - b2, 0.)), 0.), 1

@njit(cache=True)
def depth(r, ext, k, R, m, cap=60.):
    """Optical depth from a point to space; infinite if the ground is in the way."""
    tau = 0.; K = ext.size; b2 = R * R * (1 - m * m); t = R * m       # t: signed distance from the closest point
    while True:
        if t < 0 and r[k]**2 > b2: t1 = -np.sqrt(r[k]**2 - b2); d = -1
        else: t1 = np.sqrt(max(r[k + 1]**2 - b2, 0.)); d = 1
        tau += ext[k] * max(t1 - t, 0.); t = t1; k += d
        if k < 0: return np.inf
        if k >= K or tau > cap: return tau

@njit(cache=True)
def phase_at(P, mu):
    th = np.arccos(min(max(mu, -1.), 1.)); i = min(max(np.searchsorted(THETA, th) - 1, 0), THETA.size - 2)
    f = (th - THETA[i]) / (THETA[i + 1] - THETA[i])
    return P[i] * (1 - f) + P[i + 1] * f

@njit(cache=True)
def turn(d, c, phi):
    s = np.sqrt(max(1 - c * c, 0.))
    a = np.array([0., 0., 1.]) if abs(d[2]) < .9 else np.array([1., 0., 0.])
    u = np.cross(a, d); u /= np.sqrt((u * u).sum()); v = np.cross(d, u)
    return c * d + s * (np.cos(phi) * u + np.sin(phi) * v)

@njit(cache=True)
def enter(r, o, d):
    """Move a ray from outside to the top of the air; false if it misses."""
    top = r[-1] * (1 - 1e-12); R2 = (o * o).sum()
    if R2 <= top * top: return True, o
    b = (o * d).sum(); q = b * b - R2 + top * top
    if q <= 0 or b >= 0: return False, o
    return True, o + d * (-b - np.sqrt(q))

@njit(cache=True)
def path(r, sca, ext, P, cdf, A, o, d, s, nmax, first):
    """One backward path. first = 1 skips once-scattered starlight and directly lit ground seen directly."""
    ok, x = enter(r, o, d)
    if not ok: return 0.
    L = 0.; w = 1.; d = d.copy(); C = sca.shape[0]
    R = np.sqrt((x * x).sum()); k = shell(r, R)
    for n in range(nmax):
        tau = -np.log(1 - np.random.random()); m = min(max((x * d).sum() / R, -1.), 1.); hit = 0
        while True:
            t, dirn = step(r, k, R, m); e = ext[k] * t
            if e > tau:
                x = x + d * (tau / ext[k]); break
            tau -= e; x = x + d * t; k += dirn
            R = r[k + 1] if dirn < 0 else r[min(k, r.size - 1)]; x = x * (R / np.sqrt((x * x).sum()))
            if k < 0: hit = 1; break
            if k >= ext.size: return L
            m = min(max((x * d).sum() / R, -1.), 1.)
            # keep the walk consistent when grazing a face
            if dirn > 0 and m < 0: m = 1e-9
        if hit:
            k = 0; R = r[0]; nrm = x / R; ms = (nrm * s).sum()
            if ms > 0 and n >= first: L += w * A / np.pi * ms * np.exp(-depth(r, ext, 0, R, ms))
            w *= A
            if w < .05:
                if np.random.random() > w / .05: return L
                w = .05
            d = turn(nrm, np.sqrt(np.random.random()), 2 * np.pi * np.random.random())
            continue
        R = np.sqrt((x * x).sum()); R = min(max(R, r[k]), r[k + 1]); tot = 0.; ms = (x * s).sum() / R; cs = (d * s).sum()
        for c in range(C): tot += sca[c, k]
        if tot <= 0: return L
        if n >= first:
            T = depth(r, ext, k, R, ms)
            if T < 60:
                q = 0.
                for c in range(C):
                    if sca[c, k] > 0: q += sca[c, k] * phase_at(P[c], cs)
                L += w * q / ext[k] * np.exp(-T) / (4 * np.pi)
        w *= tot / ext[k]
        if w < .05:
            if np.random.random() > w / .05: return L
            w = .05
        u = np.random.random() * tot; c = 0
        while c < C - 1 and u > sca[c, k]: u -= sca[c, k]; c += 1
        u = np.random.random(); i = min(max(np.searchsorted(cdf[c], u) - 1, 0), THETA.size - 2)
        f = (u - cdf[c, i]) / max(cdf[c, i + 1] - cdf[c, i], 1e-300)
        d = turn(d, MU[i] + f * (MU[i + 1] - MU[i]), 2 * np.pi * np.random.random())
    return L

@njit(parallel=True, cache=True)
def _rays(r, sca, ext, P, cdf, A, o, d, s, spp, seed, nmax, first):
    n = o.shape[0]; out = np.zeros(n); err = np.zeros(n)
    for i in prange(n):
        np.random.seed(seed + i); a = b = 0.
        for _ in range(spp):
            v = path(r, sca, ext, P, cdf, A, o[i], d[i], s[i], nmax, first); a += v; b += v * v
        out[i] = a / spp; err[i] = np.sqrt(max(b / spp - out[i]**2, 0.) / spp)
    return out, err

def cdfs(P):
    c = np.concatenate([np.zeros((P.shape[0], 1)), np.cumsum(.5 * (P[:, 1:] + P[:, :-1]) * -np.diff(MU), axis=1)], 1)
    return c / c[:, -1:]

def radiance(world, lam, o, d, s, spp=256, seed=1, nmax=4000, first=0, L=None):
    """Radiance of rays o, d (m, unit) under a star in direction s, for one wavelength. Returns value, standard error."""
    L = L or layers(world, lam); o, d, s = (np.ascontiguousarray(np.broadcast_to(np.asarray(v, float), np.broadcast_shapes(np.shape(o), np.shape(d), np.shape(s)))).reshape(-1, 3) for v in (o, d, s))
    a, e = _rays(L.r, L.sca, L.ext, L.phase, cdfs(L.phase), L.ground, o, d, s, spp, seed, nmax, first)
    return a * L.E, e * L.E

def disc_points(n, seed=0):
    """Even points on the unit disc (sunflower)."""
    i = np.arange(n) + .5; r = np.sqrt(i / n); a = i * np.pi * (3 - 5**.5); return r * np.cos(a), r * np.sin(a)

def phase_curve(world, lam, alpha=(0.,), n=4000, spp=32, seed=1, L=None):
    """Reflected light relative to a flat Lambert disc of the planet's radius facing the star: geometric albedo x phase law."""
    L = L or layers(world, lam); top = L.r[-1]; u, v = disc_points(n); out = []
    o = np.stack([u * top, v * top, np.full(n, 4 * top)], -1); d = np.array([0., 0., -1.])
    for a in np.atleast_1d(alpha):
        I, _ = radiance(world, lam, o, d, np.array([np.sin(a), 0., np.cos(a)]), spp, seed, L=L)
        out.append(np.pi * I.mean() / L.E * (top / L.r[0])**2)
    return np.array(out)

@njit(parallel=True, cache=True)
def _bond(r, sca, ext, P, cdf, A, b, spp, seed):
    n = b.size; out = np.zeros(n)
    for i in prange(n):
        np.random.seed(seed + i)
        for _ in range(spp): out[i] += _escape(r, sca, ext, P, cdf, A, b[i])
    return out.sum() / (n * spp)

@njit(cache=True)
def _escape(r, sca, ext, P, cdf, A, b):
    x = np.array([b, 0., np.sqrt(max(r[-1]**2 - b * b, 0.)) * (1 - 1e-12)]); d = np.array([0., 0., -1.]); k = ext.size - 1; w = 1.
    R = np.sqrt((x * x).sum())
    while True:
        tau = -np.log(1 - np.random.random()); m = min(max((x * d).sum() / R, -1.), 1.); hit = False
        while True:
            t, q = step(r, k, R, m); e = ext[k] * t
            if e > tau: x = x + d * (tau / ext[k]); break
            tau -= e; x = x + d * t; k += q; R = r[k + 1] if q < 0 else r[min(k, r.size - 1)]; x = x * (R / np.sqrt((x * x).sum()))
            if k < 0: hit = True; break
            if k >= ext.size: return w
            m = min(max((x * d).sum() / R, -1.), 1.)
            if q > 0 and m < 0: m = 1e-9
        if hit:
            k = 0; R = r[0]; w *= A; d = turn(x / R, np.sqrt(np.random.random()), 2 * np.pi * np.random.random())
        else:
            R = min(max(np.sqrt((x * x).sum()), r[k]), r[k + 1]); tot = sca[:, k].sum(); w *= tot / ext[k]
            u = np.random.random() * tot; c = 0
            while c < sca.shape[0] - 1 and u > sca[c, k]: u -= sca[c, k]; c += 1
            u = np.random.random(); i = min(max(np.searchsorted(cdf[c], u) - 1, 0), THETA.size - 2); f = (u - cdf[c, i]) / max(cdf[c, i + 1] - cdf[c, i], 1e-300)
            d = turn(d, MU[i] + f * (MU[i + 1] - MU[i]), 2 * np.pi * np.random.random())
        if w < .05:
            if np.random.random() > w / .05: return 0.
            w = .05

def spherical_albedo(world, lam, n=20000, spp=4, seed=3, L=None):
    """All light sent back over all light met by the solid radius."""
    L = L or layers(world, lam); b = L.r[-1] * np.sqrt((np.arange(n) + .5) / n)
    # a ray that misses the air column loses nothing and is not reflected: subtract straight passage
    esc = _bond(L.r, L.sca, L.ext, L.phase, cdfs(L.phase), L.ground, b, spp, seed)
    straight = np.mean([np.exp(-depth(L.r, L.ext, L.ext.size - 1, L.r[-1] * (1 - 1e-12), -np.sqrt(max(1 - (x / L.r[-1])**2, 0)))) for x in b[::20]])
    return (esc - straight) * (L.r[-1] / L.r[0])**2
