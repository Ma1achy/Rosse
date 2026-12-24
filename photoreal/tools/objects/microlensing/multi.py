"""Any small number of point lenses in one plane. Positions and source in units of the total mass's theta_E,
complex numbers x + iy, lens masses e summing to 1. EXACT point images; finite sources to the grid stated."""
import numpy as np
from numba import njit

J = dict(cache=True, error_model='numpy')


@njit(**J)
def _mul(a, na, b, nb, out):
    for i in range(na + nb - 1): out[i] = 0
    for i in range(na):
        for j in range(nb): out[i + j] += a[i] * b[j]
    return na + nb - 1


@njit(**J)
def polynomial(zeta, z, e):
    """Coefficients, lowest first, of the degree n^2+1 polynomial whose roots include every image."""
    n = len(z); N = n * n + 2; c = np.zeros(N, np.complex128)
    P = np.zeros(n + 1, np.complex128); P[0] = 1; k = 1; t = np.zeros(N, np.complex128); f = np.zeros(2, np.complex128)
    for i in range(n):
        f[0] = -z[i]; f[1] = 1; k = _mul(P, k, f, 2, t); P[:k] = t[:k]
    Q = np.zeros(n + 1, np.complex128)
    for i in range(n):
        a = np.zeros(n + 1, np.complex128); a[0] = e[i]; k = 1
        for j in range(n):
            if j != i: f[0] = -z[j]; f[1] = 1; k = _mul(a, k, f, 2, t); a[:k] = t[:k]
        Q += a
    R = np.zeros((n, n + 1), np.complex128)
    for i in range(n): R[i] = (np.conj(zeta) - np.conj(z[i])) * P + Q
    a = np.zeros(N, np.complex128); a[0] = 1; k = 1
    for i in range(n): k = _mul(a, k, R[i], n + 1, t); a[:k] = t[:k]
    f[0] = -zeta; f[1] = 1; k = _mul(a, k, f, 2, t); c[:k] = t[:k]
    for i in range(n):
        a[:] = 0; a[0] = e[i]; k = 1
        for j in range(n):
            if j != i: k = _mul(a, k, R[j], n + 1, t); a[:k] = t[:k]
        k = _mul(a, k, P, n + 1, t)
        for j in range(k): c[j] -= t[j]
    return c


@njit(**J)
def roots(c, r, warm):
    """Aberth's method, all roots together. r holds the start if warm. Returns sweeps used."""
    n = len(c) - 1
    if not warm:
        s = 0.
        for i in range(n): s = max(s, 2 * abs(c[i] / c[n])**(1 / (n - i)))
        for i in range(n): r[i] = min(s, 3.) * (.35 + .65 * (i + 1) / n) * np.exp(1j * (2.399963 * i + .4))
    for it in range(200):
        big = 0.
        for i in range(n):
            p = c[n]; d = 0j; m = abs(c[n]); a = abs(r[i])
            for k in range(n - 1, -1, -1): d = d * r[i] + p; p = p * r[i] + c[k]; m = m * a + abs(c[k])
            if abs(p) < 4e-16 * m: continue
            s = 0j
            for j in range(n):
                if j != i:
                    q = r[i] - r[j]
                    if q != 0: s += 1 / q
            w = p / d if d != 0 else 1e-3 + 1e-3j
            h = w / (1 - w * s); r[i] -= h; big = max(big, abs(h) / max(abs(r[i]), 1e-3))
        if big < 1e-14: break
    return it + 1


@njit(**J)
def shoot(x, z, e):
    """Lens equation: image place -> source place, and det of the map."""
    a = 0j; s = 0j
    for k in range(len(z)): d = x - z[k]; a += e[k] / np.conj(d); s += e[k] / (d * d)
    return x - a, 1 - abs(s)**2


@njit(**J)
def solve(zeta, z, e, r, warm):
    """Images of a point. r is the root store, kept between calls. Returns (positions, signed magnification, count)."""
    c = polynomial(zeta, z, e); n = len(r)
    if abs(c[n]) < 1e-13: zeta += 1e-9 + 1e-9j; c = polynomial(zeta, z, e)  # leading term gone: exact alignment
    roots(c, r, warm)
    im = np.zeros(n, np.complex128); mu = np.zeros(n); k = 0
    for i in range(n):
        x = r[i]; b, det = shoot(x, z, e); d0 = abs(b - zeta)
        if d0 > 1e-3 + 1e-2 * abs(det): continue
        ok = False
        for it in range(8):           # Newton on the true equation: a false root moves away
            s = 0j
            for j in range(len(z)): s += e[j] / (x - z[j])**2
            f = zeta - b; det = 1 - abs(s)**2
            if abs(f) < 1e-13 * (1 + abs(zeta)): ok = True; break
            if det == 0: break
            h = (f - np.conj(s) * np.conj(f)) / det
            if abs(h) > .1: break
            x += h; b, det = shoot(x, z, e)
        ok = ok or abs(b - zeta) < 1e-10
        if not ok or abs(x - r[i]) > 1e-4 * (1 + 0 * abs(x)) + 1e-6: continue
        for j in range(k):
            if abs(im[j] - x) < 1e-11: ok = False
        if ok: im[k] = x; mu[k] = 1 / det; k += 1
    return im, mu, k


@njit(**J)
def magnify(path, z, e):
    """Point-source magnification and image count along a path; z may be (n,) or (len(path), n) for an orbiting lens."""
    n = z.shape[-1]; r = np.zeros(n * n + 1, np.complex128); A = np.zeros(len(path)); C = np.zeros(len(path), np.int64)
    for i in range(len(path)):
        q = z[i] if z.shape[0] == len(path) else z[0]
        im, mu, k = solve(path[i], q, e, r, i > 0)
        if k % 2 != (n + 1) % 2 or k < n + 1: im, mu, k = solve(path[i], q, e, r, False)
        for j in range(k): A[i] += abs(mu[j])
        C[i] = k
    return A, C


@njit(**J)
def critical(z, e, nphi=720):
    """Critical curve and caustic points: roots of sum e/(x-z)^2 = exp(i phi). Shape (nphi, 2n)."""
    n = len(z); X = np.zeros((nphi, 2 * n), np.complex128); r = np.zeros(2 * n, np.complex128)
    P2 = np.zeros(2 * n + 1, np.complex128); S = np.zeros(2 * n + 1, np.complex128); t = np.zeros(2 * n + 1, np.complex128); f = np.zeros(2, np.complex128)
    P2[0] = 1; k = 1
    for i in range(n):
        for _ in range(2): f[0] = -z[i]; f[1] = 1; k = _mul(P2, k, f, 2, t); P2[:k] = t[:k]
    for i in range(n):
        a = np.zeros(2 * n + 1, np.complex128); a[0] = e[i]; k = 1
        for j in range(n):
            if j == i: continue
            for _ in range(2): f[0] = -z[j]; f[1] = 1; k = _mul(a, k, f, 2, t); a[:k] = t[:k]
        S += a
    for p in range(nphi):
        c = P2 * np.exp(2j * np.pi * p / nphi) - S
        roots(c, r, p > 0); X[p] = r
    Y = X.copy()
    for p in range(nphi):
        for j in range(2 * n): Y[p, j] = shoot(X[p, j], z, e)[0]
    return X, Y


# --- finite source --------------------------------------------------------------------------------
@njit(**J)
def _seen(tab, key):
    m = len(tab) - 1; h = (key * -7046029254386353131) & m
    while tab[h] != 0:
        if tab[h] == key: return True
        h = (h + 1) & m
    tab[h] = key; return False


@njit(**J)
def fill(zeta, rho, gam, z, e, h, crit, caus, size=22):
    """Finite source by flooding the images: walk image-plane cells of side h whose ray lands on the source, adding its
    brightness. Starts: the images of the centre, and every critical point whose caustic point is on the source; no image
    island can be missed, since one that holds no image of the centre must contain such a point.
    Edge cells use the linearised map for partial cover and the mean of the square-root edge. Returns (A, cells visited)."""
    tab = np.zeros(1 << size, np.int64); lim = (1 << size) * 6 // 10; stack = np.zeros((1 << size, 2), np.int32); n = 0
    r = np.zeros(len(z)**2 + 1, np.complex128); im, mu, k = solve(zeta, z, e, r, False)
    org = z[-1]                      # grid tied to the last (lightest) lens for precision
    OFF = 1 << 30
    for i in range(k + caus.size):
        if i < k: x = im[i] - org
        else:
            j = i - k
            if abs(caus.flat[j] - zeta) > rho * 1.02: continue
            x = crit.flat[j] - org
        a, b = int(np.floor(x.real / h)), int(np.floor(x.imag / h))
        if not _seen(tab, ((a + OFF) << 31) + b + OFF + 1): stack[n, 0] = a; stack[n, 1] = b; n += 1
    tot = 0.; cells = 0
    while n:
        n -= 1; a, b = stack[n, 0], stack[n, 1]; cells += 1
        x = org + (a + .5) * h + 1j * (b + .5) * h
        s = 0j; bend = 0j
        for j in range(len(z)): d = x - z[j]; bend += e[j] / np.conj(d); s += e[j] / (d * d)
        y = x - bend - zeta; d = abs(y)
        # reach of the cell on the source along the outward normal: rows of the map (I, conj s)
        w = y / d if d > 0 else 1 + 0j
        g = w + np.conj(s) * np.conj(w)  # gradient of |y| in the image plane, up to conjugation
        g = np.conj(np.conj(w) + s * w)
        gx, gy = abs(g.real) * h, abs(g.imag) * h
        lo, hi = min(gx, gy), max(gx, gy); t = rho - d
        if t <= -(lo + hi) / 2: continue
        if t >= (lo + hi) / 2: cov = 1.
        else:                        # area of a square cut by a line
            q = abs(t)
            if q <= (hi - lo) / 2: c = .5 - q / hi
            else: c = ((lo + hi) / 2 - q)**2 / (2 * lo * hi) if lo > 0 else 0.
            cov = 1 - c if t > 0 else c
        if t > 4 * (lo + hi): tot += 1 - gam * (1 - 1.5 * np.sqrt(max(1 - (d / rho)**2, 0.)))
        else:                        # mean over the cell of the square-root edge, exact for a straight edge
            l = max(lo, .02 * hi); p2 = (l + hi) / 2; m2 = (hi - l) / 2; m = 0.
            for v, sg in ((t + p2, 1.), (t + m2, -1.), (t - m2, -1.), (t - p2, 1.)):
                if v > 0: m += sg * v**2.5
            m *= .37712361663282534 / (l * hi * np.sqrt(rho)) * np.sqrt(1 - min(max(t, 0.) / rho, 1.) / 2)
            tot += cov * (1 - gam) + 1.5 * gam * m
        if cells > lim: break
        for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            if not _seen(tab, ((a + p + OFF) << 31) + b + q + OFF + 1): stack[n, 0] = a + p; stack[n, 1] = b + q; n += 1
    return tot * h * h / (np.pi * rho * rho), cells


@njit(**J)
def rays(zeta, rho, gam, z, e, half, n):
    """TRUTH for tests: blind ray shooting over a square of the image plane."""
    h = 2 * half / n; tot = 0.
    for i in range(n):
        for j in range(n):
            x = (-half + (i + .5) * h) + 1j * (-half + (j + .5) * h); y, _ = shoot(x, z, e); d = abs(y - zeta) / rho
            if d < 1: tot += 1 - gam * (1 - 1.5 * np.sqrt(1 - d * d))
    return tot * h * h / (np.pi * rho * rho)


_K = np.exp(1j * np.pi / 4 * np.arange(8))


def _nearest(path, caus, rho):
    """Distance from each path point to the nearest caustic sample."""
    c = caus.ravel(); return np.array([np.abs(c - p).min() for p in path]) if len(c) else np.full(len(path), 9e9)


def light(path, rho, gam, z, e, cells=24, near=3., stats=None):
    """The light curve as the engine would compute it: 13-point multipole sum away from caustics, flood fill near them.
    gam may be a list (one per band); returns shape (bands, len(path)). z as in magnify; orbiting lenses allowed."""
    path = np.asarray(path, complex); gs = np.atleast_1d(np.asarray(gam, float)); z = np.atleast_2d(np.asarray(z, complex)); e = np.asarray(e, float)
    mov = z.shape[0] == len(path) and len(path) > 1; rho = max(rho, 1e-12)
    pts = [path] + [path + rho * k for k in _K] + [path + .5 * rho * k for k in _K[::2]]
    A = np.array([magnify(p, z, e)[0] for p in pts]); A0 = A[0]
    plus = A[1:9:2].mean(0) - A0; cross = A[2:9:2].mean(0) - A0; half = A[9:].mean(0) - A0
    A2 = (16 * half - plus) / 3; A4 = (plus + cross) / 2 - A2
    out = np.stack([A0 + A2 / 2 * (1 - g / 5) + A4 / 3 * (1 - 11 * g / 35) for g in gs])
    if mov: dist = np.array([np.abs(critical(q, e, 180)[1].ravel() - p).min() for p, q in zip(path, z)])
    else: X, Y = critical(z[0], e, 4000); dist = _nearest(path, Y, rho)
    far = np.clip(np.minimum(dist / rho - near, 2 - 1e3 * np.abs(A4) / A0), 0, 1); far = far * far * (3 - 2 * far); todo = np.where(far < 1)[0]; used = 0   # smooth change-over
    for i in todo:
        if mov: X, Y = critical(z[i], e, 4000)
        # at a high peak the ring holds A pi cells^2 cells: coarser ones there, or fill() would stop at its limit and lose light
        n = min(cells, max(np.sqrt(4e5 / (np.pi * min(A0[i], 3 / rho))), 3.))
        for b, g in enumerate(gs):
            while True:
                v, c = fill(path[i], rho, g, z[i if mov else 0], e, rho / n, X, Y)
                if c <= (1 << 22) * 6 // 10 or n < 1: break
                n /= 2
            out[b, i] = far[i] * out[b, i] + (1 - far[i]) * v; used += c if b == 0 else 0
    if stats is not None: stats.update(filled=len(todo), cells=used, points=len(path))
    return out


def binary(s, q):
    """Two lenses a distance s apart, mass ratio q, origin at the centre of mass, heavy one on the left."""
    return np.array([-s * q / (1 + q), s / (1 + q)], complex), np.array([1 / (1 + q), q / (1 + q)])


def track(t, t0, u0, te, alpha):
    """Straight source path: closest approach u0 to the origin at t0, moving at angle alpha to the lens axis."""
    return ((np.asarray(t, float) - t0) / te + 1j * u0) * np.exp(1j * alpha)


def orbit(t, a, period, incl, node, phase, ecc=0., arg=0.):
    """Projected separation (complex, units of a) of a Kepler pair. Closed form in t apart from Kepler's equation."""
    M = 2 * np.pi * (np.asarray(t, float) / period) + phase; E = M + ecc * np.sin(M)
    for _ in range(30): E = E - (E - ecc * np.sin(E) - M) / (1 - ecc * np.cos(E))
    x, y = np.cos(E) - ecc, np.sqrt(1 - ecc * ecc) * np.sin(E); w = (x + 1j * y) * np.exp(1j * arg)
    return a * (w.real + 1j * w.imag * np.cos(incl)) * np.exp(1j * node)
