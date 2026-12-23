"""The far sky read through any map without losing light. Uses the first pass's galaxy, dust and real stars (moving-observer/sky.py).

New here:
- Every star is held twice: as a point, and in a second pyramid of maps. Where a pixel covers a large patch of sky (near the edge of
  the dark, deep inside) the map is read; elsewhere the points are drawn. One weight, fixed on the star mesh, shares the light, so
  the total is kept. The first pass drew points only, and dropped them wherever a mesh cell was strongly squeezed.
- Pixels that cover a long thin patch are read along its length (up to 16 reads), not blurred both ways.
- Light beyond the stored bands: the X-ray and gamma background, warm local gas, and the radio sky, as closed forms (PRIOR levels).
"""
import math, os
import numpy as np
from numba import njit, prange
import hole as H                                            # noqa: F401  (keeps import order the same everywhere)
import observer as O, spectra as S, camera as C, sky as K, galaxy as G, units as U
J = dict(error_model='numpy', cache=True)
LAM = np.linspace(.40, .70, 8)
def _weights():
    M = np.zeros((3, 8)); x = np.interp(S.UM, LAM, np.arange(8)); i = np.clip(x.astype(int), 0, 6); f = x - i
    for k, w in ((i, 1 - f), (i + 1, f)): np.add.at(M.T, k, S.EYE * w[:, None])
    return M
WE = _weights(); _cl = np.linspace(.36, .80, 441); CIE = U.cie(_cl) * 683e-3
LU = G.LINES[:, 0].copy()


def beyond():
    """I_nu (cgs) of the smooth sky outside the stored bands on a log grid of rest wavelength, um. PRIOR levels:
    X-ray background 11 photons/s/cm2/sr/keV at 1 keV, index 1.4, cut at 40 keV; local gas at 1e6 K, 0.1 to 0.8 keV; radio 20 K at 408 MHz, index 2.6."""
    lu = np.linspace(math.log(1e-9), math.log(1e8), 1600); um = np.exp(lu); nu = S.nu(um); kev = U.H * nu / U.KEV; I = 11 * kev**-.4 * np.exp(-kev / 40) * U.H * 1.0 * 1.0 * (kev > .1)   # photons/keV * h = erg/Hz / erg * erg
    I += 25 * np.exp(-kev / .1) * U.H * (kev > .1) + 2 * U.KB * (nu / U.C)**2 * 20 * (nu / 4.08e8)**-2.6 * (um > 900); return lu, np.log(np.maximum(I, 1e-300))
BL, BI = beyond()


def _calm(l):
    """The made-up sky has one glowing cloud 20 degrees wide at 3000 rayleigh in H alpha; the real sky keeps such light to a degree or so
    (PRIOR). Bright line light is held back smoothly above 250 rayleigh, all lines together so their ratios stay."""
    R = 1e6 / (4 * np.pi) * 3.03e-12; return (l / (1 + l[..., :1] / (250 * R))**.8).astype(np.float32)


class Stars:
    """Star list, binned (first pass's records)."""
    star_light = K.Sky.star_light


class Sky:
    """Prepared once and then mapped from disc, so several processes share one copy in memory."""
    def __init__(self, w=3072, faint=11.5):
        d = os.path.join(S.HERE, 'cache', f'sky2-{w}-{faint}'); done = os.path.join(d, 'done.npy')
        if not os.path.exists(done): self._prepare(d, w, faint); np.save(done, 1)
        g = lambda n: np.load(os.path.join(d, n + '.npy'), mmap_mode='r').view(np.ndarray); self.lb = tuple(g(f'lb{k}') for k in range(8)); self.ll = tuple(g(f'll{k}') for k in range(8)); self.st = tuple(g(f'sl{k}') for k in range(7)); s = self.s = Stars(); s.n, s.T, s.av, s.disc, s.start = (g(k) for k in ('n', 'T', 'av', 'disc', 'start')); s.nl = 512; self.um0, self.per = (float(x) for x in g('bands'))

    @staticmethod
    def _prepare(d, w, faint):
        s = K.Sky(w, faint); s._bins(512); os.makedirs(d, exist_ok=True); put = lambda n, a: np.save(os.path.join(d, n + '.npy'), a); h = 512
        for k in range(8): put(f'lb{k}', s.lb[k]); put(f'll{k}', np.ascontiguousarray(_calm(s.l[k])))
        for k in ('n', 'T', 'av', 'disc', 'start'): put(k, np.ascontiguousarray(getattr(s, k)))
        put('bands', np.array([math.log2(s.B.um[0]), float(s.B.per)]))
        # stars into a map of 0.35 degrees
        b = np.zeros((h, 2 * h, s.B.n), np.float32); la = np.arcsin(np.clip(s.n[:, 2], -1, 1)); j = np.minimum(((np.pi / 2 - la) / np.pi * h).astype(int), h - 1); i = np.minimum(((np.arctan2(s.n[:, 1], s.n[:, 0]) + np.pi) / (2 * np.pi) * 2 * h).astype(int), 2 * h - 1); om = (np.cos(j / h * np.pi) - np.cos((j + 1) / h * np.pi)) * np.pi / h
        for k, um in enumerate(s.B.um): np.add.at(b[..., k], (j, i), (s.disc * U.planck_nu(S.nu(um), s.T) * np.exp(-s.av / 1.086 * S.extinction(max(um, .0912))) / om).astype(np.float32))
        for k in range(7): put(f'sl{k}', b.astype(np.float32)); b = K.half(b)

    def diffuse(self, Q, gc, gain, foot, share=None, turn=None):
        """XYZ. foot: (.., 2, 3) the two sides of a pixel on the sky, or one angle. share: how much of the stars' light comes from the map."""
        sh = Q.shape[:-1]; q = Q.reshape(-1, 3); f = np.ascontiguousarray(foot.reshape(-1, 2, 3)); w = np.zeros(len(q)) if share is None else share.ravel().astype(float); return _sky(np.ascontiguousarray(q), np.broadcast_to(gc, sh).ravel().astype(float), np.broadcast_to(gain, sh).ravel().astype(float), f, w, self.lb, self.ll, self.st, self.um0, self.per).reshape(sh + (3,))

    def total(self, gc=1.): """Light of all stars, lux."""; return self.s.star_light(np.arange(len(self.s.n)), np.full(len(self.s.n), gc)).sum(0)


@njit(inline='always', **J)
def _bil(M, u, v):
    h, w = M.shape[:2]; x = u * w - .5; y = min(max(v * h - .5, 0.), h - 1.001); i = int(math.floor(x)); j = int(y); return j, i % w, (i + 1) % w, x - i, y - j


@njit(**J)
def _add(pyr, foot, u, v, wt, x0, lin, I, n, res):
    """Adds log-blended bands at 8 wavelengths, each standing for a slice of colour, so the ultraviolet end of the table fades in without steps; x0 = place among the bands of each. lin: the map holds light, not
    its logarithm. The star map must: blending logarithms of a map full of single stars loses nearly half of their light."""
    lev = min(max(math.log2(max(foot, 1e-9) / (math.pi / res)), 0.), len(pyr) - 1.001); k = int(lev); fr = lev - k
    for up in range(2):
        q = wt * (fr if up else 1 - fr)
        if q <= 0: continue
        M = pyr[k + up]; j, a, b, x, y = _bil(M, u, v); p, r, s, t = (1 - x) * (1 - y), x * (1 - y), (1 - x) * y, x * y; ia = int(math.floor(min(x0[0], x0[7]))); ib = int(math.floor(max(x0[0], x0[7]))) + 1
        if ib < 0 or ia >= n - 1: continue
        ia = max(ia, 0); ib = min(max(ib, 1), n - 1); B = np.empty(ib - ia + 1)
        for c in range(ia, ib + 1): B[c - ia] = p * M[j, a, c] + r * M[j, b, c] + s * M[j + 1, a, c] + t * M[j + 1, b, c]
        if lin:
            for c in range(ib - ia + 1): B[c] = math.log(max(B[c], 1e-38))
        for c in range(8):
            z = x0[c]
            if z <= -.23 or z >= n - 1: continue
            e = min((z + .23) / .46, 1.); z = max(z, 0.); i = int(z); f = z - i; I[c] += e * q * math.exp(B[i - ia] * (1 - f) + B[i + 1 - ia] * f)


@njit(parallel=True, **J)
def _sky(q, gc, gain, foot, share, lb, ll, st, um0, per):
    n = len(q); o = np.zeros((n, 3)); nb = lb[0].shape[2]; h0 = lb[0].shape[0]; hs = st[0].shape[0]
    for i in prange(n):
        if gain[i] <= 0: continue
        g = gc[i]; A, B = foot[i, 0], foot[i, 1]; aa = (A * A).sum(); bb = (B * B).sum(); ab = (A * B).sum(); d = math.sqrt((aa - bb)**2 + 4 * ab * ab); s1 = math.sqrt((aa + bb + d) / 2); s2 = math.sqrt(max((aa + bb - d) / 2, 0.)); s2 = max(s2, s1 / 16); s2 = min(max(s2, 1e-9), 1.5); s1 = min(s1, 3.)
        m = int(min(max(math.ceil(s1 / max(s2, math.pi / h0 * .7) - .25), 1.), 16.)); t = .5 * math.atan2(2 * ab, aa - bb); ax = np.cos(t) * A + math.sin(t) * B; w = math.sqrt((ax * ax).sum()); ax = ax / max(w, 1e-30); I = np.zeros(8); x0 = np.empty(8)
        for c in range(8): x0[c] = (math.log2(max(LAM[c] * g, 1e-12)) - um0) * per
        L = np.zeros(len(LU))
        for k in range(m):
            z = (k + .5) / m - .5; ang = z * s1; p = q[i] * math.cos(ang) + ax * math.sin(ang); w = 1 / math.sqrt((p * p).sum()); u = (math.atan2(p[1], p[0]) + math.pi) / (2 * math.pi); v = (math.pi / 2 - math.asin(min(max(p[2] * w, -1.), 1.))) / math.pi
            _add(lb, s2, u, v, 1 / m, x0, False, I, nb, h0)
            if share[i] > 0: _add(st, s2, u, v, share[i] / m, x0, True, I, nb, hs)
            lev = min(max(math.log2(s2 / (math.pi / h0)), 0.), len(ll) - 1.); M = ll[int(lev + .5)]; j, a, b, x, y = _bil(M, u, v)
            for c in range(len(LU)):
                lam = LU[c] / g
                if .36 < lam < .80: L[c] += ((1 - y) * ((1 - x) * M[j, a, c] + x * M[j, b, c]) + y * ((1 - x) * M[j + 1, a, c] + x * M[j + 1, b, c])) / m
        for c in range(8):
            y = (math.log(LAM[c] * g) - BL[0]) / (BL[1] - BL[0])
            if 0 <= y < len(BL) - 1: j = int(y); y -= j; I[c] += math.exp(BI[j] * (1 - y) + BI[j + 1] * y)
            y = U_HCK / (LAM[c] * g * 2.7255); I[c] += BNU / (LAM[c] * g)**3 / (math.exp(y) - 1) if y < 500 else 0.
            for e in range(3): o[i, e] += WE[e, c] * I[c] * gain[i]
        for c in range(len(LU)):
            if L[c] > 0:
                y = (LU[c] / g - .36) / .001; j = int(y); y -= j
                for e in range(3): o[i, e] += L[c] * gain[i] * g * (CIE[j, e] * (1 - y) + CIE[j + 1, e] * y)
    return o
U_HCK = U.H * U.C / 1e-4 / U.KB; BNU = 2 * U.H * U.C / 1e-12


# ---- a view through a map ------------------------------------------------------------------------------------------------------
def feet(f, cam, d, x, y, e=.5, ref=None):
    """Two sides of each pixel's patch on the sky, by differences of the map itself. f(d) -> Q, dark."""
    out = []
    for ox, oy in ((e, 0), (0, e)):
        p, _ = cam.rays(x + ox, y + oy); m, _ = cam.rays(x - ox, y - oy); a, ka = f(p); b, kb = f(m); v = (a - b) / (2 * e); bad = ka | kb; v[bad] = np.where((~ka)[..., None], a - ref, ref - b)[bad] * 2; v[ka & kb] = .5; out.append(v)
    return np.stack(out, -2)


def _edge(cam, f, k, x, y, Q, g, dark, tr, gas, n=8):
    """Pixels on the edge of the dark: 8 more rays each. Changes the arrays in place, returns the share of the pixel that sees sky."""
    b = np.zeros(dark.shape, bool); d = dark
    for ax in (0, 1): c = np.diff(d, axis=ax); b |= np.pad(c, [(0, 1), (0, 0)] if ax == 0 else [(0, 0), (0, 1)]) | np.pad(c, [(1, 0), (0, 0)] if ax == 0 else [(0, 0), (1, 0)])
    cov = np.ones(d.shape); j, i = np.nonzero(b)
    if not len(j): return cov
    u = (np.arange(n) + .5) / n - .5; v = (np.arange(n) * .618) % 1 - .5; q, _ = cam.rays(x[j, i][:, None] + u, y[j, i][:, None] + v); Q2, g2, k2, t2, c2 = f(q, k); cov[j, i] = (~k2).mean(1); s = np.argmin(k2, 1); a = np.arange(len(j)); any_ = ~k2.all(1)
    Q[j, i] = np.where(any_[:, None], Q2[a, s], Q[j, i]); g[j, i] = np.where(any_, g2[a, s], g[j, i]); dark[j, i] = ~any_; tr[j, i] = np.where(any_, (t2 * ~k2).sum(1) / np.maximum((~k2).sum(1), 1), 0); gas[j, i] = c2.mean(1); return cov


def view(sky, cam, f, colour=1., beaming=1., ss=1, m=3, sig=.5, turn=None, stars=True, pool=1):
    """f(d, seed) -> Q, g, dark, let, gas. The one drawing call: sky through a map, dimmed by what is in front, plus the gas."""
    T = np.eye(3) if turn is None else turn; W, Hh = cam.w, cam.h; img = np.zeros((Hh, W, 3)); let = np.zeros((Hh, W)); X, Y = np.meshgrid(np.arange(-m, W + 2 * m, m) * 1., np.arange(-m, Hh + 2 * m, m) * 1.); V, okv = cam.rays(X, Y); Qm, gm, km, _, _ = f(V, -1); Qm = Qm @ T.T; km = km | ~okv
    # share of the star light that comes from the map: 0 where a mesh cell sees little sky, 1 where it is squeezed or touches the dark
    e = np.zeros(X.shape); n = np.zeros(X.shape)
    for ax in (0, 1):
        D = np.linalg.norm(np.diff(Qm, axis=ax), axis=-1); D = np.where(np.minimum(np.take(~km, range(1, X.shape[ax]), ax), np.take(~km, range(X.shape[ax] - 1), ax)), D, 9.); a = [slice(None)] * 2; b = [slice(None)] * 2; a[ax] = slice(1, None); b[ax] = slice(None, -1)
        for s_ in (a, b): e[tuple(s_)] = np.maximum(e[tuple(s_)], D)
    e = e / m; z = np.clip((np.log2(e + 1e-12) - math.log2(math.radians(.35))) / 2., 0, 1); shm = z * z * (3 - 2 * z)
    for k in range(ss):
        ox, oy = ((k + .5) / ss, ((k * .618) % 1 + .5 / ss) % 1) if ss > 1 else (.5, .5); x, y = np.meshgrid(np.arange(W) + ox, np.arange(Hh) + oy); d, ok = cam.rays(x, y); Q, g, dark, tr, gas = f(d, k); cov = _edge(cam, f, k, x, y, Q, g, dark, tr, gas); Q = Q @ T.T; g = np.where(dark, 1, g)
        F = np.empty(Q.shape[:-1] + (2, 3))                   # neighbour differences, one-sided next to the dark
        for ax, c in ((1, 0), (0, 1)):
            D = np.diff(Q, axis=ax); good = ~(np.take(dark, range(1, Q.shape[ax]), ax) | np.take(dark, range(Q.shape[ax] - 1), ax)); z0 = [(0, 0)] * 3; z1 = [(0, 0)] * 3; z0[ax] = (0, 1); z1[ax] = (1, 0); D = D * good[..., None]; a, b = np.pad(D, z0), np.pad(D, z1); ga, gb = np.pad(good, z0[:2]), np.pad(good, z1[:2]); c_ = ga * 1. + gb; F[..., c, :] = (a + b) / np.maximum(c_, 1)[..., None]; F[..., c, :][c_ == 0] = .3
        u, v = (x + m) / m, (y + m) / m; i, j = u.astype(int), v.astype(int); u -= i; v -= j; w = (shm[j, i] * (1 - u) + shm[j, i + 1] * u) * (1 - v) + (shm[j + 1, i] * (1 - u) + shm[j + 1, i + 1] * u) * v
        gc = g**colour; gain = np.where(dark | ~ok, 0, g**(4 * beaming) / gc) * tr * cov; img += (sky.diffuse(Q, gc, gain, F, w if stars else None) + gas * ok[..., None]) / ss; let += tr / ss
    if stars:
        s = sky.s; idx, x, y, gg, mu = _find(Qm, gm, ~km & (shm < 1), V, X, Y, s.n, s.start, s.nl); gc = gg**colour; gain = gg**(4 * beaming) / gc; u, v = (x + m) / m, (y + m) / m; i, j = np.clip(u.astype(int), 0, X.shape[1] - 2), np.clip(v.astype(int), 0, X.shape[0] - 2); u -= i; v -= j
        w = 1 - ((shm[j, i] * (1 - u) + shm[j, i + 1] * u) * (1 - v) + (shm[j + 1, i] * (1 - u) + shm[j + 1, i + 1] * u) * v); tr = let[np.clip(y.astype(int), 0, Hh - 1), np.clip(x.astype(int), 0, W - 1)]; c = s.star_light(idx, gc) * (gain / gc**3 * mu * w * tr)[:, None]; C.splat(img, x, y, c / cam.omega(x, y)[:, None], sig)
    return img



@njit(inline='always', **J)
def _tri(a, b, c): return a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])


@njit(**J)
def _row(j, Q, g, ok, V, X, Y, n, start, nl, out, at):
    """Stars inside the mapped triangles of mesh row j. Counts only when out is empty."""
    w = Q.shape[1]; nw = 2 * nl; k0 = at; fill = out.shape[0] > 0
    for i in range(w - 1):
        for t in range(2):
            if t: bj, bi = j + 1, i
            else: bj, bi = j, i + 1
            if not (ok[j, i] and ok[bj, bi] and ok[j + 1, i + 1]): continue
            A, B, D = Q[j, i], Q[bj, bi], Q[j + 1, i + 1]; m0, m1, m2 = A[0] + B[0] + D[0], A[1] + B[1] + D[1], A[2] + B[2] + D[2]; r = math.sqrt(m0 * m0 + m1 * m1 + m2 * m2)
            if r < 1e-6: continue
            m0 /= r; m1 /= r; m2 /= r; co = min(A[0] * m0 + A[1] * m1 + A[2] * m2, B[0] * m0 + B[1] * m1 + B[2] * m2, D[0] * m0 + D[1] * m1 + D[2] * m2)
            if co < .2: continue
            dt = _tri(A, B, D)
            if dt == 0: continue
            rad = math.acos(min(co, 1.)) + 1e-7; lat = math.asin(min(max(m2, -1.), 1.)); lon = math.atan2(m1, m0)
            r0 = max(int((math.pi / 2 - lat - rad) / math.pi * nl), 0); r1 = min(int((math.pi / 2 - lat + rad) / math.pi * nl), nl - 1); full = abs(lat) + rad >= math.pi / 2 - .01; dl = math.pi if full else math.asin(min(math.sin(rad) / math.cos(lat), 1.)); c0 = int(math.floor((lon - dl + math.pi) / (2 * math.pi) * nw)); c1 = int(math.floor((lon + dl + math.pi) / (2 * math.pi) * nw))
            if full or c1 - c0 >= nw - 1: c0 = 0; c1 = nw - 1
            for y in range(r0, r1 + 1):
                for x in range(c0, c1 + 1):
                    z = y * nw + x % nw
                    for s in range(start[z], start[z + 1]):
                        p = n[s]
                        if p[0] * m0 + p[1] * m1 + p[2] * m2 < co - 1e-7: continue
                        u = _tri(p, B, D) / dt
                        if u < 0: continue
                        v = _tri(p, D, A) / dt
                        if v < 0: continue
                        q = _tri(p, A, B) / dt
                        if q < 0: continue
                        if fill:
                            k = u + v + q; o = out[at]; o[0] = s; o[1] = (u * X[j, i] + v * X[bj, bi] + q * X[j + 1, i + 1]) / k; o[2] = (u * Y[j, i] + v * Y[bj, bi] + q * Y[j + 1, i + 1]) / k; o[3] = (u * g[j, i] + v * g[bj, bi] + q * g[j + 1, i + 1]) / k; o[4] = abs(_tri(V[j, i], V[bj, bi], V[j + 1, i + 1]) / dt)
                        at += 1
    return at - k0


@njit(parallel=True, **J)
def _find2(Q, g, ok, V, X, Y, n, start, nl):
    h = Q.shape[0] - 1; c = np.zeros(h + 1, np.int64); e = np.empty((0, 5))
    for j in prange(h): c[np.int64(j) + 1] = _row(np.int64(j), Q, g, ok, V, X, Y, n, start, nl, e, 0)
    c = np.cumsum(c); o = np.empty((c[-1], 5))
    for j in prange(h): _row(np.int64(j), Q, g, ok, V, X, Y, n, start, nl, o, c[j])
    return o


def _find(Q, g, ok, V, X, Y, n, start, nl):
    """Every image of every star through the mesh: star, place on the screen, g, solid angle seen / on the sky."""
    o = _find2(np.ascontiguousarray(Q), g, ok, np.ascontiguousarray(V), X, Y, n, start, nl); return o[:, 0].astype(np.int64), o[:, 1], o[:, 2], o[:, 3], o[:, 4]
