"""The cheap sky: two small tables and a short march, for thin and thick air alike.

Direct light and once-scattered light keep their exact phase functions. All later light is carried by its mean J and
its flux vector F (a P1, or Eddington, closure), stored against height and star angle:
    source(travel direction) = albedo * (J + 3 g F.direction)
APPROXIMATE in that closure only; the geometry is a sphere, every order of scattering is included, energy is kept.
Forward peaks are moved into the direct beam (delta scaling, f = g^2).
The forward peak itself is drawn with a third of its own depth: between never and always being scattered out of view.
Also here: Hillaire's 2020 closure on the same shells, so the two approximations can be compared on their own."""
import numpy as np
from numba import njit, prange
from scipy.sparse.linalg import LinearOperator, gmres
from optics import THETA, MU
from worlds import layers
from truth import phase_at, enter, shell

NMU, NTAU = 48, 128
def mu_axis(n=NMU):
    """Star cosines, crowded about the horizon."""
    u = np.linspace(-1, 1, n); return np.sign(u) * (.35 * np.abs(u)**2.2 + .65 * np.abs(u)**2.2 * np.abs(u))

@njit(cache=True)
def _loc(ax, x):
    i = min(max(np.searchsorted(ax, x) - 1, 0), ax.size - 2); return i, min(max((x - ax[i]) / (ax[i + 1] - ax[i]), 0.), 1.)

@njit(cache=True)
def _tau_table(r, ext, ax):
    from_top = np.zeros((r.size, ax.size))
    for i in range(r.size):
        for j in range(ax.size):
            # a star below the horizon keeps the grazing ray's depth; the march tests the shadow itself
            R = r[i]; m = max(ax[j], -np.sqrt(1 - (r[0] / R)**2)); b2 = min(R * R * (1 - m * m), R * R); tau = 0.; t = R * m
            if m < 0: b2 = max(b2, r[0]**2)
            k = i - 1 if (m < 0 and i > 0) else i
            while k < ext.size:
                if t < 0 and r[k]**2 > b2: t1 = -np.sqrt(r[k]**2 - b2); q = -1
                else: t1 = np.sqrt(max(r[k + 1]**2 - b2, 0.)); q = 1
                tau += ext[k] * max(t1 - t, 0.); t = t1; k += q
                if k < 0: k = 0; t = -t                      # grazing, by rounding
            from_top[i, j] = min(tau, 1e3)
    return from_top

@njit(cache=True)
def trace(r, x, d, buf):
    """Shell crossings along a ray inside the air: distances and shell index of each piece. Returns count, hits_ground."""
    R = np.sqrt((x * x).sum()); m = (x * d).sum() / R; b2 = max(R * R * (1 - m * m), 0.); t = R * m; t0 = t; K = r.size - 1
    k = min(max(np.searchsorted(r, R) - 1, 0), K - 1)
    if m < 0 and k > 0 and abs(R - r[k]) < 1e-9 * R: k -= 1
    if m >= 0 and k < K - 1 and abs(R - r[k + 1]) < 1e-9 * R: k += 1
    n = 0; buf[0, 0] = 0.
    if m < 0 and abs(R - r[0]) < 1e-9 * R: return 0, True
    while True:
        if t < 0 and r[k]**2 > b2: t1 = -np.sqrt(r[k]**2 - b2); q = -1
        else: t1 = np.sqrt(max(r[k + 1]**2 - b2, 0.)); q = 1
        n += 1; buf[n, 0] = max(t1, t) - t0; buf[n, 1] = k; t = max(t1, t); k += q
        if k < 0: return n, True
        if k >= K: return n, False

@njit(cache=True)
def _weights(D):
    """Integral of exp(-t) times a source linear from 1 at the near end, or at the far end."""
    if D < 1e-3: return .5 * D - D * D / 6, .5 * D - D * D / 3
    e = np.exp(-D); far = (1 - e) / D - e; return 1 - e - far, far

@njit(cache=True)
def _march(r, sca, ext, P, Q, ext2, tau2, om, g3, A, ax, tauT, M, Gd, x, d, s, single, multi, ground, peak, at):
    """Light arriving at x from direction d. M[i, j] = (J, F up, F toward the star's horizon)."""
    buf = np.empty((2 * r.size + 4, 2)); n, hit = trace(r, x, d, buf); L = 0.; T = 1.; T2 = 1.; C = sca.shape[0]
    cs = (d * s).sum(); ph = np.empty(C); pk = np.zeros(C)
    for c in range(C):
        ph[c] = phase_at(Q[c], cs)
        if peak: pk[c] = phase_at(P[c], cs) - ph[c]
    for i in range(n):
        k = int(buf[i + 1, 1]); D = ext[k] * (buf[i + 1, 0] - buf[i, 0]); Sv = [0., 0.]; Sp = [0., 0.]; single_k = peak_k = 0.
        for c in range(C): single_k += sca[c, k] * ph[c]; peak_k += sca[c, k] * pk[c]
        single_k /= 4 * np.pi * ext[k]; peak_k /= 4 * np.pi * ext2[k]
        for e in range(2):
            y = x + d * buf[i + e, 0]; R = np.sqrt((y * y).sum()); ms = (y * s).sum() / R; j, fj = _loc(ax, ms)
            a = min(max((R - r[k]) / (r[k + 1] - r[k]), 0.), 1.); v = 0.
            if single:
                if ms > 0 or R * R * (1 - ms * ms) > r[0]**2:
                    jt, ft = _loc(at, ms); t00 = tauT[k, jt] * (1 - ft) + tauT[k, jt + 1] * ft; t11 = tauT[k + 1, jt] * (1 - ft) + tauT[k + 1, jt + 1] * ft
                    v += single_k * np.exp(-(t00 * (1 - a) + t11 * a))
                    if peak: Sp[e] = peak_k * np.exp(-((tau2[k, jt] * (1 - ft) + tau2[k, jt + 1] * ft) * (1 - a) + (tau2[k + 1, jt] * (1 - ft) + tau2[k + 1, jt + 1] * ft) * a))
            if multi:
                sh = np.sqrt(max(1 - ms * ms, 1e-12)); dz = (y * d).sum() / R; dh = (cs - ms * dz) / sh
                q0 = (1 - a) * (1 - fj); q1 = (1 - a) * fj; q2 = a * (1 - fj); q3 = a * fj
                J = q0 * M[k, j, 0] + q1 * M[k, j + 1, 0] + q2 * M[k + 1, j, 0] + q3 * M[k + 1, j + 1, 0]
                Fz = q0 * M[k, j, 1] + q1 * M[k, j + 1, 1] + q2 * M[k + 1, j, 1] + q3 * M[k + 1, j + 1, 1]
                Fh = q0 * M[k, j, 2] + q1 * M[k, j + 1, 2] + q2 * M[k + 1, j, 2] + q3 * M[k + 1, j + 1, 2]
                q = J - g3[k] * (Fz * dz + Fh * dh); v += om[k] * (max(q, 0.) if multi == 2 else q)   # light leaves along -d
            Sv[e] = v
        wn, wf = _weights(D); L += T * (wn * Sv[0] + wf * Sv[1]); T *= np.exp(-D)
        if peak: D = ext2[k] * (buf[i + 1, 0] - buf[i, 0]); wn, wf = _weights(D); L += T2 * (wn * Sp[0] + wf * Sp[1]); T2 *= np.exp(-D)
    if hit and ground:
        y = x + d * buf[n, 0]; ms = (y * s).sum() / np.sqrt((y * y).sum()); j, fj = _loc(ax, ms); E = 0.
        if single and ms > 0: jt, ft = _loc(at, ms); E += ms * np.exp(-(tauT[0, jt] * (1 - ft) + tauT[0, jt + 1] * ft))
        if multi: E += Gd[j] * (1 - fj) + Gd[j + 1] * fj
        L += T * A / np.pi * E
    return L, T

@njit(parallel=True, cache=True)
def _apply(r, sca, ext, Q, om, g3, A, ax, tauT, M, Gd, wd, md, ph, single, multi, at):
    """One flight of light: moments at every node of the light arriving there."""
    out = np.zeros_like(M); og = np.zeros_like(Gd); I = r.size; Nm = ax.size
    for q in prange(I * Nm):
        i = q // Nm; j = q % Nm; ms = ax[j]; sh = np.sqrt(max(1 - ms * ms, 0.)); s = np.array([sh, 0., ms]); x = np.array([0., 0., r[i]])
        a = b = c = 0.; dn = 0.
        for u in range(md.size):
            st = np.sqrt(1 - md[u]**2)
            for p in range(ph.size):
                d = np.array([st * np.cos(ph[p]), st * np.sin(ph[p]), md[u]])
                if i == I - 1 and md[u] > 0: continue
                L, _ = _march(r, sca, ext, Q, Q, ext, tauT, om, g3, A, ax, tauT, M, Gd, x, d, s, single, multi, True, False, at)
                w = wd[u] / ph.size * L; a += w; b += w * md[u]; c += w * d[0]
                if i == 0 and md[u] > 0: dn += w * md[u]
        out[i, j, 0] = a; out[i, j, 1] = -b; out[i, j, 2] = -c        # flux points the way light travels
        if i == 0: og[j] = dn * 4 * np.pi
    return out, og

class Sky:
    """Tables for one world at one wavelength. L: radiance per unit star irradiance until multiplied by E."""
    def __init__(self, world, lam, K=36, n_mu=NMU, up=8, around=6, closure='moments', L=None, delta=2., peak=.35):
        L = L or layers(world, lam, K); self.L = L; g = L.g; f = np.where(g > 0, np.abs(g)**delta, 0.)
        self.r = L.r; self.sca = L.sca * (1 - f)[:, None]; self.ext = L.ext - (L.sca * f[:, None]).sum(0)
        self.P = L.phase / (1 - f)[:, None]                          # Nakajima-Tanaka: true phase, scaled depth
        gs = (g - f) / (1 - f); tot = self.sca.sum(0); self.om = tot / self.ext; self.g3 = 3 * (self.sca * gs[:, None]).sum(0) / np.maximum(tot, 1e-300)
        self.ax = mu_axis(n_mu); self.at = mu_axis(NTAU); self.tauT = _tau_table(self.r, self.ext, self.at); self.E = L.E; self.A = L.ground
        x, w = np.polynomial.legendre.leggauss(up); self.md = np.concatenate([-(x + 1) / 2, (x + 1) / 2]); self.wd = np.concatenate([w, w]) / 4
        self.ph = (np.arange(around) + .5) * np.pi / around; self.iterations = 0
        # the table's own single scattering uses the truncated phase function
        Pt = np.array([L.phase[0]] + [(1 - q * q) / (1 + q * q - 2 * q * MU)**1.5 for q in gs[1:]]); Pt /= -np.trapezoid(Pt, MU, axis=1)[:, None] / 2; self.Q = Pt
        self.ext2 = self.ext + peak * (L.sca * f[:, None]).sum(0); self.tau2 = _tau_table(self.r, self.ext2, self.at)
        shape = (self.r.size, n_mu, 3); Z = np.zeros(shape); G0 = np.zeros(n_mu); N = Z.size
        if closure == 'hillaire': self._hillaire(Pt, shape); return
        ap = lambda M, G, si, mu_: _apply(self.r, self.sca, self.ext, Pt, self.om, self.g3, self.A, self.ax, self.tauT, M, G, self.wd, self.md, self.ph, si, mu_, self.at)
        b = np.concatenate([v.ravel() for v in ap(Z, G0, True, 0)])
        def op(v):
            self.iterations += 1; m, gd = ap(np.ascontiguousarray(v[:N].reshape(shape)), np.ascontiguousarray(v[N:]), False, 1); return v - np.concatenate([m.ravel(), gd.ravel()])
        v, info = gmres(LinearOperator((N + n_mu,) * 2, matvec=op, dtype=float), b, x0=b, rtol=1e-4, atol=0, restart=40, maxiter=5)
        self.info = info; self.M = v[:N].reshape(shape).copy(); self.Gd = v[N:].copy()

    def _hillaire(self, Pt, shape):
        """Second-order light with isotropic phase, times the geometric series 1/(1 - f)."""
        iso = np.ones_like(Pt); Z = np.zeros(shape); G0 = np.zeros(shape[1]); one = Z.copy(); one[..., 0] = 1.; g0 = self.g3 * 0
        a = lambda M, G, si, mu_, A: _apply(self.r, self.sca, self.ext, iso, self.om, g0, A, self.ax, self.tauT, M, G, self.wd, self.md, self.ph, si, mu_, self.at)
        L2, G2 = a(Z, G0, True, 0, self.A); f, _ = a(one, G0, False, 1, 0.)
        self.M = Z; self.M[..., 0] = L2[..., 0] / (1 - f[..., 0]); self.Gd = G0; self.g3 = g0; self.iterations = 2

    def radiance(self, o, d, s, single=True, multi=True, ground=True):
        o, d, s = (np.ascontiguousarray(np.broadcast_to(np.asarray(v, float), np.broadcast_shapes(np.shape(o), np.shape(d), np.shape(s)))).reshape(-1, 3) for v in (o, d, s))
        a, T = _rays(self.r, self.sca, self.ext, self.P, self.Q, self.ext2, self.tau2, self.om, self.g3, self.A, self.ax, self.tauT, self.M, self.Gd, o, d, s, single, 2 * multi, ground, self.at)
        return a * self.E, T
    def irradiance(self, mu_s):
        """Direct and diffuse light on level ground, W m^-2 um^-1. Direct includes the forward peak."""
        d = np.interp(mu_s, self.at, self.tauT[0]); return np.maximum(mu_s, 0) * np.exp(-d) * self.E, np.interp(mu_s, self.ax, self.Gd) * self.E

@njit(parallel=True, cache=True)
def _rays(r, sca, ext, P, Q, ext2, tau2, om, g3, A, ax, tauT, M, Gd, o, d, s, single, multi, ground, at):
    n = o.shape[0]; out = np.zeros(n); T = np.ones(n)
    for i in prange(n):
        ok, x = enter(r, o[i], d[i])
        if ok: out[i], T[i] = _march(r, sca, ext, P, Q, ext2, tau2, om, g3, A, ax, tauT, M, Gd, x, d[i], s[i], single, multi, ground, True, at)
    return out, T

def phase_curve(sky, alpha=0., n=4000):
    from truth import disc_points
    top = sky.r[-1]; u, v = disc_points(n); o = np.stack([u * top, v * top, np.full(n, 4 * top)], -1)
    I, _ = sky.radiance(o, np.array([0., 0., -1.]), np.array([np.sin(alpha), 0., np.cos(alpha)])); return np.pi * I.mean() / sky.E * (top / sky.r[0])**2
