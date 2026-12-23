"""Coarse flow of a disc, solved once per object (or once per entry of a shared library) in the background.

Two-dimensional gas on a log-polar grid with planets, optional self-gravity and cooling, and sand that drifts to high pressure.
Staggered mesh, van Leer transport, von Neumann-Richtmyer viscosity, orbital advection by whole cells (method: Stone & Norman 1992;
Masset 2000; self-gravity by FFT on a log grid as in Baruteau & Masset 2008). Own code from the published equations.
Units: radius 1 = reference orbit, G Mstar = 1, one orbit there = 2 pi.
EXACT to the grid: gas dynamics in a thin sheet. APPROXIMATE: no height, softened planets, sand without back-reaction.
"""
import math, os, sys, time
import numpy as np
from numba import njit
from scipy import fft as sfft

F = np.float32; ZERO, HALF, ONE, TWO, TINY = F(0), F(0.5), F(1), F(2), F(1e-9)


@njit(cache=True, fastmath=True)
def slopes_r(q, d):
    n, m = q.shape
    for j in range(m): d[0, j] = 0.0; d[n - 1, j] = 0.0
    for i in range(1, n - 1):
        for j in range(m):
            a = q[i, j] - q[i - 1, j]; b = q[i + 1, j] - q[i, j]; p = a * b
            d[i, j] = TWO * p / (a + b) if p > ZERO else ZERO


@njit(cache=True, fastmath=True)
def slopes_t(q, d):
    n, m = q.shape
    for i in range(n):
        for j in range(1, m - 1):
            a = q[i, j] - q[i, j - 1]; b = q[i, j + 1] - q[i, j]; p = a * b
            d[i, j] = TWO * p / (a + b) if p > ZERO else ZERO
        for j in (0, m - 1):
            a = q[i, j] - q[i, j - 1]; b = q[i, (j + 1) % m] - q[i, j]; p = a * b
            d[i, j] = TWO * p / (a + b) if p > ZERO else ZERO


@njit(cache=True, fastmath=True)
def move_r(S, Q, vr, rf, dt, w, d, fl):
    """Radial transport of S and of the list Q (amounts per area) carried by S's mass flux."""
    n, m = S.shape; dl = math.log(rf[1] / rf[0]); slopes_r(S, d)
    for i in range(1, n):
        k = F(dt / (rf[i] * dl)); a = F(rf[i] * dt)
        for j in range(m):
            v = vr[i, j]; c = v * k
            s = S[i - 1, j] + HALF * (ONE - c) * d[i - 1, j] if v > ZERO else S[i, j] - HALF * (ONE + c) * d[i, j]
            fl[i, j] = s * v * a
    for j in range(m): fl[0, j] = ZERO; fl[n, j] = ZERO
    g = np.zeros((n + 1, m), np.float32)
    for q in range(Q.shape[0]):
        A = Q[q]
        for i in range(n):
            for j in range(m): w[i, j] = A[i, j] / S[i, j]
        slopes_r(w, d)
        for i in range(1, n):
            k = F(dt / (rf[i] * dl))
            for j in range(m):
                f = fl[i, j]; c = vr[i, j] * k
                g[i, j] = f * (w[i - 1, j] + HALF * (ONE - c) * d[i - 1, j] if f > ZERO else w[i, j] - HALF * (ONE + c) * d[i, j])
        for i in range(n):
            ar = F(2 / (rf[i + 1]**2 - rf[i]**2))
            for j in range(m): A[i, j] += (g[i, j] - g[i + 1, j]) * ar
    for i in range(n):
        ar = F(2 / (rf[i + 1]**2 - rf[i]**2))
        for j in range(m): S[i, j] = max(S[i, j] + (fl[i, j] - fl[i + 1, j]) * ar, TINY)


@njit(cache=True, fastmath=True)
def move_t(S, Q, vt, rc, dt, w, d, fl, g):
    """Azimuthal transport with velocity vt (already without the whole-cell part)."""
    n, m = S.shape; dp = 2 * math.pi / m; slopes_t(S, d)
    for i in range(n):
        k = F(dt / (rc[i] * dp))
        for j in range(m):
            c = vt[i, j] * k; o = j - 1 if j else m - 1
            fl[i, j] = c * (S[i, o] + HALF * (ONE - c) * d[i, o] if c > ZERO else S[i, j] - HALF * (ONE + c) * d[i, j])
        fl[i, m] = fl[i, 0]
    for q in range(Q.shape[0]):
        A = Q[q]
        for i in range(n):
            for j in range(m): w[i, j] = A[i, j] / S[i, j]
        slopes_t(w, d)
        for i in range(n):
            k = F(dt / (rc[i] * dp))
            for j in range(m):
                f = fl[i, j]; c = vt[i, j] * k; o = j - 1 if j else m - 1
                g[i, j] = f * (w[i, o] + HALF * (ONE - c) * d[i, o] if f > ZERO else w[i, j] - HALF * (ONE + c) * d[i, j])
            g[i, m] = g[i, 0]
            for j in range(m): A[i, j] += g[i, j] - g[i, j + 1]
    for i in range(n):
        for j in range(m): S[i, j] = max(S[i, j] + fl[i, j] - fl[i, j + 1], TINY)


@njit(cache=True, fastmath=True)
def pack(S, vr, vt, D, E, rc, Q):
    n, m = S.shape
    for i in range(n):
        r = F(rc[i])
        for j in range(m):
            s = S[i, j]
            Q[0, i, j] = s * vr[i, j]; Q[1, i, j] = s * vr[i + 1, j] if i + 1 < n else ZERO
            Q[2, i, j] = s * vt[i, j] * r; Q[3, i, j] = s * vt[i, j + 1 if j + 1 < m else 0] * r; Q[4, i, j] = D[i, j]; Q[5, i, j] = E[i, j]


@njit(cache=True, fastmath=True)
def unpack(S, Q, sh, rc, S2, vr, vt, D, E):
    """Apply the whole-cell shift and rebuild velocities at faces."""
    n, m = S.shape; L = np.empty((4, m), np.float32); old = np.zeros(m, np.float32); olds = np.ones(m, np.float32)
    for i in range(n):
        k = sh[i] % m; ir = F(1 / rc[i])
        for j in range(m):
            o = j - k
            if o < 0: o += m
            S2[i, j] = S[i, o]; D[i, j] = max(Q[4, i, o], F(1e-12)); E[i, j] = Q[5, i, o]
            L[0, j] = Q[0, i, o]; L[1, j] = Q[1, i, o]; L[2, j] = Q[2, i, o]; L[3, j] = Q[3, i, o]
        for j in range(m):
            o = j - 1 if j else m - 1
            vt[i, j] = (L[2, j] + L[3, o]) * ir / (S2[i, j] + S2[i, o])
            vr[i, j] = (L[0, j] + old[j]) / (S2[i, j] + olds[j]) if i else ZERO
        for j in range(m): old[j] = L[1, j]; olds[j] = S2[i, j]


@njit(cache=True, fastmath=True)
def source(S, vr, vt, P, gr, gt, rf, rc, dt, dl, cosj, sinj, pl, h0, flare, ax, ay):
    """Pressure, star, planets (softened by 0.5 of the layer height), curvature. gr, gt: self-gravity at faces."""
    n, m = S.shape; dp = 2 * math.pi / m; new = np.empty((2, m))
    vr0 = vr.copy()
    ch, sh = math.cos(dp / 2), math.sin(dp / 2)
    for i in range(n):
        r = rc[i]; q = rf[i]; H = h0 * r**(1 + flare); Hq = h0 * q**(1 + flare)
        for j in range(m):
            jm = j - 1 if j else m - 1
            c, s = cosj[j], sinj[j]
            if i > 0:
                jp = j + 1 if j + 1 < m else 0
                vm = 0.25 * (vt[i, j] + vt[i, jp] + vt[i - 1, j] + vt[i - 1, jp])
                a = -2 * (P[i, j] - P[i - 1, j]) / ((S[i, j] + S[i - 1, j]) * q * dl) - 1 / (q * q) + vm * vm / q + gr[i, j] - ax * c - ay * s
                for k in range(pl.shape[0]):
                    dx, dy = pl[k, 0] - q * c, pl[k, 1] - q * s; e = 0.5 * Hq
                    d3 = dx * dx + dy * dy + e * e; d3 = pl[k, 2] / (d3 * math.sqrt(d3))
                    a += d3 * (dx * c + dy * s)
                new[i & 1, j] = vr[i, j] + dt * a
            cf, sf = c * ch + s * sh, s * ch - c * sh                      # face j - 1/2
            a = -2 * (P[i, j] - P[i, jm]) / ((S[i, j] + S[i, jm]) * r * dp) + gt[i, j] + ax * sf - ay * cf
            for k in range(pl.shape[0]):
                dx, dy = pl[k, 0] - r * cf, pl[k, 1] - r * sf; e = 0.5 * H
                d3 = dx * dx + dy * dy + e * e; d3 = pl[k, 2] / (d3 * math.sqrt(d3))
                a += d3 * (-dx * sf + dy * cf)
            vt[i, j] += dt * a
        if i > 1:
            for j in range(m): vr[i - 1, j] = new[(i - 1) & 1, j]
    for j in range(m): vr[n - 1, j] = new[(n - 1) & 1, j]


@njit(cache=True, fastmath=True)
def viscosity(S, vr, vt, e, rc, dt, dl, nu, heat):
    """Shock viscosity (coefficient 2) in both directions. Heats the gas when an energy is carried."""
    n, m = S.shape; dp = 2 * math.pi / m; qr = np.zeros((n, m), np.float32); qt = np.zeros((n, m), np.float32)
    for i in range(n):
        for j in range(m):
            a = vr[i + 1, j] - vr[i, j] if i + 1 < n else 0.0
            b = vt[i, j + 1 if j + 1 < m else 0] - vt[i, j]
            if a < 0: qr[i, j] = 2.0 * S[i, j] * a * a
            if b < 0: qt[i, j] = 2.0 * S[i, j] * b * b
            if heat:
                e[i, j] -= dt * (qr[i, j] * a / (rc[i] * dl) + qt[i, j] * b / (rc[i] * dp))
    for i in range(n):
        for j in range(m):
            jm = j - 1 if j else m - 1
            if i > 0: vr[i, j] -= dt * 2 * (qr[i, j] - qr[i - 1, j]) / ((S[i, j] + S[i - 1, j]) * rc[i] * dl)
            vt[i, j] -= dt * 2 * (qt[i, j] - qt[i, jm]) / ((S[i, j] + S[i, jm]) * rc[i] * dp)


@njit(cache=True, fastmath=True)
def sand(D, S, P, rf, rc, dt, dl, stokes, diff):
    """Drift of large grains up the pressure gradient (short stopping time), and turbulent mixing. First order upwind."""
    n, m = S.shape; dp = 2 * math.pi / m; Fr = np.zeros((n + 1, m), np.float32)
    for i in range(1, n):
        om = rf[i]**-1.5; dx = rf[i] * dl
        for j in range(m):
            sg = 0.5 * (S[i, j] + S[i - 1, j]); st = min(stokes / max(sg * rf[i]**0.5, 0.05), 0.4)
            v = st / om * (P[i, j] - P[i - 1, j]) / (sg * dx); lim = 0.4 * dx / dt; v = min(max(v, -lim), lim)
            K = min(diff * P[i, j] / S[i, j] / om, 0.2 * dx * dx / dt)
            Fr[i, j] = (v * (D[i - 1, j] if v > 0 else D[i, j]) - K * sg * (D[i, j] / S[i, j] - D[i - 1, j] / S[i - 1, j]) / dx) * rf[i] * dt
    for i in range(n):
        ar = 0.5 * (rf[i + 1]**2 - rf[i]**2); om = rc[i]**-1.5; dx = rc[i] * dp; f0 = 0.0; first = 0.0
        for j in range(m):
            jm = j - 1 if j else m - 1
            sg = 0.5 * (S[i, j] + S[i, jm]); st = min(stokes / max(sg * rc[i]**0.5, 0.05), 0.4)
            v = st / om * (P[i, j] - P[i, jm]) / (sg * dx); lim = 0.4 * dx / dt; v = min(max(v, -lim), lim)
            K = min(diff * P[i, j] / S[i, j] / om, 0.2 * dx * dx / dt)
            f = (v * (D[i, jm] if v > 0 else D[i, j]) - K * sg * (D[i, j] / S[i, j] - D[i, jm] / S[i, jm]) / dx) * dt / dx
            if j: qd = f0 - f; D[i, jm] = max(D[i, jm] + qd, 1e-12)
            else: first = f
            f0 = f
        D[i, m - 1] = max(D[i, m - 1] + f0 - first, 1e-12)
        for j in range(m): D[i, j] = max(D[i, j] + (Fr[i, j] - Fr[i + 1, j]) / ar, 1e-12)


class Gravity:
    """Sheet gravity by FFT on the log grid: with u = ln r, r times the force is a convolution of S r; softening `soft` H."""

    def __init__(self, n, m, dl, rc, soft):
        N = 2 * n; dp = 2 * math.pi / m
        u = np.fft.fftfreq(N, 1 / N) * dl; p = np.arange(m) * dp; U, V = np.meshgrid(u, p, indexing='ij')
        d = 2 * (np.cosh(U) - np.cos(V)) + soft**2 * np.exp(U)
        self.kr = sfft.rfft2(-(np.exp(U / 2) - np.exp(-U / 2) * np.cos(V)) * d**-1.5 * dl * dp); self.kt = sfft.rfft2(-np.sin(V) * np.exp(-U / 2) * d**-1.5 * dl * dp)
        self.rc, self.n, self.shape = rc[:, None], n, (N, m)

    def __call__(self, S):
        """Accelerations at cell centres (r and phi)."""
        q = sfft.rfft2(S * self.rc, self.shape); s = 1 / self.rc
        return sfft.irfft2(q * self.kr, self.shape)[:self.n] * s, sfft.irfft2(q * self.kt, self.shape)[:self.n] * s


def solve(name, planets=(), h0=0.06, flare=0.2, orbits=40, nr=384, nt=768, r0=0.2, r1=5.0, gamma=1.0, edge=2.2, mass=0.0, beta=0.0, seed=1, noise=0.01,
          stokes=0.04, diff=1e-4, cavity=0.0, sgam=1.4, infall=0.0, soft=0.3, log=True):
    """planets: (radius, mass ratio, azimuth[, grow time in orbits]). mass > 0 turns self-gravity on (disc over star mass inside `edge`);
    beta > 0 carries an energy with cooling time beta / Omega. infall > 0 adds a lumpy stream landing at r = 1.3 to 3. Returns dict of maps."""
    rng = np.random.default_rng(seed); dl = math.log(r1 / r0) / nr; rf = r0 * np.exp(dl * np.arange(nr + 1)); rc = 0.5 * (rf[1:] + rf[:-1]); dp = 2 * math.pi / nt
    ph = (np.arange(nt) + 0.5) * dp; cosj, sinj = np.cos(ph), np.sin(ph); R = rc[:, None]
    base = (rc**-gamma * np.exp(-(rc / edge)**2) + 2e-4)
    if cavity: base *= 0.01 + 0.99 / (1 + np.exp(-(rc / cavity - 1) / 0.08))
    if mass: base *= mass / (2 * math.pi * np.sum(base * rc * rc * dl) * 1)
    norm = base[np.argmin(abs(rc - 1))]; cs2 = (h0 * rc**flare)**2 / rc
    S = base[:, None] * (1 + noise * rng.normal(size=(nr, nt))); D = S * 0.01
    P0 = base * cs2; dP = np.gradient(P0, rc) / base; ax = ay = 0.0
    grav = Gravity(nr, nt, dl, rc, soft * h0) if mass else None
    gr = np.zeros((nr, nt)); gt = np.zeros((nr, nt)); g0 = 0
    if grav: g0 = grav(base[:, None] * np.ones((nr, nt)))[0].mean(1)
    vk = np.sqrt(np.maximum(1 / rc + rc * dP - rc * g0, 1e-3)); vt = vk[:, None] * np.ones((nr, nt)); vr = np.zeros((nr, nt)); vt0 = vt.copy()
    E = S * cs2[:, None] / (sgam - 1); w, d, S2 = (np.empty((nr, nt), 'f4') for _ in range(3)); fl = np.zeros((nr + 1, nt), 'f4'); fl2, g2 = (np.zeros((nr, nt + 1), 'f4') for _ in range(2)); Q = np.empty((6, nr, nt), 'f4')
    S, D, E, vr, vt, gr, gt, vt0 = (a.astype('f4') for a in (S, D, E, vr, vt, gr, gt, vt0)); csf, bf, cs2f = np.sqrt(cs2)[:, None].astype('f4'), base[:, None].astype('f4'), cs2[:, None].astype('f4')
    damp_r = np.zeros(nr); a = r0 * 1.25; b = r1 / 1.25
    damp_r = np.where(rc < a, ((a - rc) / (a - r0))**2, 0) + np.where(rc > b, ((rc - b) / (r1 - b))**2, 0); dampO = damp_r * rc**-1.5 * 3; damped = np.nonzero(damp_r)[0]
    t = 0.0; T = orbits * 2 * math.pi; step = 0; t0 = time.time(); shift_cols = np.arange(nt); pl = np.zeros((0, 3))
    clumps = rng.uniform(0, 1, (int(6 * orbits), 4))
    while t < T:
        if beta: cs = np.sqrt(sgam * (sgam - 1) * E / S)
        else: cs = csf
        if step % 10 == 0:
            dx = (R * dl).astype('f4'); lim = 0.42 / math.sqrt((((np.abs(vt - vt.mean(1, keepdims=True)) + cs)**2 + (np.abs(vr) + cs)**2) / dx**2).max())
        dt = min(lim, T - t + 1e-9)
        if len(planets):
            pl = np.array([(p[0] * math.cos(p[2] + t * p[0]**-1.5), p[0] * math.sin(p[2] + t * p[0]**-1.5), p[1] * min(1, t / (2 * math.pi * (p[3] if len(p) > 3 else 10)))) for p in planets])
            ax, ay = (pl[:, 2] * pl[:, 0] / np.hypot(pl[:, 0], pl[:, 1])**3).sum(), (pl[:, 2] * pl[:, 1] / np.hypot(pl[:, 0], pl[:, 1])**3).sum()
        P = (sgam - 1) * E if beta else S * cs2f
        if grav and step % 2 == 0:
            cr, ct = grav(S); gr[1:] = 0.5 * (cr[1:] + cr[:-1]); gt = (0.5 * (ct + np.roll(ct, 1, 1))).astype('f4')
        source(S, vr, vt, P, gr, gt, rf, rc, dt, dl, cosj, sinj, pl.reshape(-1, 3), h0, flare, ax, ay)
        viscosity(S, vr, vt, E, rc, dt, dl, 0.0, beta > 0)
        if beta:
            div = np.zeros_like(S); div[:-1] = (vr[1:] * rf[1:-1, None] - vr[:-1] * rf[:-2, None]) / (R[:-1]**2 * dl) ; div += (np.roll(vt, -1, 1) - vt) / (R * dp)
            E *= np.exp(np.clip(-(sgam - 1) * div * dt, -.5, .5)); Eq = S * cs2[:, None] / (sgam - 1)
            E += (Eq - E) * (1 - np.exp(-dt / (beta * R**1.5))); E = np.maximum(E, 0.5 * Eq)
        for i in damped:
            k = F(math.exp(-dt * dampO[i])); vr[i] *= k; vt[i] = vt0[i] + (vt[i] - vt0[i]) * k; S[i] = bf[i] + (S[i] - bf[i]) * k
        vr[0] = 0
        if infall and step % 5 == 0:
            for c in clumps:                                                       # each lump lands for a while, then stops
                on = c[0] * T; life = (0.3 + c[1]) * 2 * math.pi
                if on < t < on + life:
                    q = 1.3 * (2.3)**c[2]; f0 = 1.0 + 0.7 * math.sin(6.28 * c[3]) + q**-1.5 * (t - on) * 0.6
                    a = np.nonzero(abs(rc / q - 1) < 0.18)[0]; a = slice(a[0], a[-1] + 1); dph = (ph - f0 + math.pi) % (2 * math.pi) - math.pi
                    dS = (infall * norm * 5 * dt * np.exp(-0.5 * ((rc[a] / q - 1) / 0.05)**2)[:, None] * np.exp(-0.5 * (dph / 0.18)**2)).astype('f4')
                    S[a] += dS; D[a] += F(0.01) * dS; E[a] += dS * cs2f[a] / (sgam - 1); vr[a] -= dS / S[a] * F(0.3 * q**-0.5)
        sand(D, S, P, rf, rc, dt, dl, stokes * norm, diff)
        pack(S, vr, vt, D, E, rc, Q); move_r(S, Q, vr, rf, dt, w, d, fl)
        mean = vt.mean(1); n = np.rint(mean * dt / (rc * dp)).astype(np.int64)
        move_t(S, Q, vt - (n * rc * dp / dt).astype('f4')[:, None], rc, dt, w, d, fl2, g2); unpack(S, Q, n, rc, S2, vr, vt, D, E); S, S2 = S2, S
        t += dt; step += 1
        if log and step % 500 == 0: print(name, f'orbit {t / 6.2832:.1f} step {step} {1e3 * (time.time() - t0) / step:.0f} ms/step  max S/base {(S / base[:, None]).max():.2f}', flush=True)
        if step % 200 == 0 and not np.isfinite(S).all(): raise RuntimeError('blew up')
    out = dict(rc=rc, S=(S / norm).astype('f4'), D=(D / norm / 0.01).astype('f4'), base=base / norm, vr=vr.astype('f4'), vt=vt.astype('f4'), planets=np.array([(p[0], p[1], (p[2] + t * p[0]**-1.5) % (2 * math.pi)) for p in planets]).reshape(-1, 3),
               T=((sgam - 1) * E / S / cs2[:, None]).astype('f4') if beta else np.ones((1, 1), 'f4'), h0=h0, flare=flare, orbits=orbits, steps=step, seconds=time.time() - t0)
    os.makedirs('cache', exist_ok=True); np.savez(f'cache/flow-{name}.npz', **out); return out


# The shared library: a few dimensionless flows; every disc is one of them scaled, turned, and mirrored in the seed's choice.
LIBRARY = dict(
    trio=dict(planets=((0.55, 2.5e-4, 1.0, 5), (1.0, 1.0e-3, 4.0, 8), (2.1, 6e-4, 0.3, 6)), h0=0.065, orbits=34, stokes=0.03),
    chain=dict(planets=((0.42, 1.2e-4, 0.0, 4), (0.8, 1.6e-4, 2.0, 5), (1.45, 2.5e-4, 5.0, 5), (2.5, 3e-4, 3.0, 4)), h0=0.05, orbits=34, stokes=0.04),
    arms=dict(planets=((2.9, 6e-3, 0.5, 2),), h0=0.09, orbits=26, edge=1.6, stokes=0.03),
    cavity=dict(planets=((0.62, 3e-3, 2.0, 5),), h0=0.075, orbits=34, cavity=0.75, stokes=0.05),
    heavy=dict(h0=0.075, orbits=9, mass=0.5, beta=9.0, sgam=1.6, noise=0.03, edge=1.9, stokes=0.02),
    fed=dict(h0=0.085, orbits=12, mass=0.3, beta=8.0, sgam=1.6, noise=0.03, infall=0.05, edge=1.8, stokes=0.02),
    pair=dict(planets=((0.45, 2e-2, 0.0, 2),), h0=0.08, orbits=18, cavity=0.8, stokes=0.04),
    calm=dict(h0=0.07, orbits=16, infall=0.05, noise=0.05, stokes=0.03),
)

if __name__ == '__main__':
    for name in sys.argv[2:]: solve(name, nr=int(sys.argv[1]), nt=2 * int(sys.argv[1]), **LIBRARY[name])
