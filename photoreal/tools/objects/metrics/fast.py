"""The fast form. Every Carter-separable family runs through one kernel; only coefficients change.

Mino time, u = 1/r, unit direction n, photon constants E, L (axial) and K (Carter's constant):
    (u')^2 = U(u),   u'' = U'(u)/2
    n'' = -Q(z) n + Q'(z)/2 (zhat - z n) - J'(z) (n x n')          z = n.zhat
    phi' = W Krad/Delta - residue(z),  added as a rotation about the axis
Q = |n'|^2 and J = sin^2(theta) phi'_pole are polynomials in z that stay finite on the axis. The last term of n'' is new
here: a NUT charge acts on the direction like a magnetic monopole. With J' = 0, Q = q + a^2 z^2 this is the Kerr form
of black-holes.md 3.1. No square roots, turning points, poles or infinity (u = 0 is an ordinary point).

For the Plebanski-Demianski family (Kerr, charge, NUT, Lambda, acceleration) U is ONE QUARTIC and Q one quadratic,
so all of it costs what Kerr costs. EXACT equations; the only error is the step.
"""
import numpy as np
import spacetimes as S


class Family:
    """Polynomials of one (metric, ray) pair. `radial(E, L, K)` returns coefficients of U, lowest power first."""

    def __init__(self, m):
        self.m, P = m, m.P; self.polar = (0., 0., 1.)  # a3, a4, xi
        k = m.kind; self.nut = 0.
        if k == S.PD:
            self.a, self.nut = P[7], P[8]; self.polar = (P[9], P[10], P[11]); al = self.a + self.nut
            self.D = P[2:7][::-1].copy(); self.F = np.array([1., 0, al * al]); self.W = np.array([0., 0, self.a * P[11]]); self.A5 = np.array([1.])
        elif k == S.SEN:
            self.a = P[3]; b2 = P[4]**2 / P[2]; self.D = np.array([0, 0, 1., b2 - 2 * P[2], self.a**2][::1])[2:]
            self.D = np.array([0., 0., 1., b2 - 2 * P[2], self.a**2]); self.F = np.array([1., b2, self.a**2]); self.W = np.array([0., 0, self.a]); self.A5 = np.array([1.])
        elif k == S.JOHANNSEN:
            a, M = P[3], P[2]; self.a = a; self.D = np.array([0., 0., 1., -2 * M, a * a])
            self.F = np.convolve([1., 0, a * a], [1., 0, 0, P[4] * M**3]); self.W = a * np.array([0., 0, 1., 0, P[5] * M * M]); self.A5 = np.array([1., 0, P[6] * M * M])
        else: raise ValueError('not a polynomial separable family: use trace.py')

    def constants(self, y):
        """E, L, K from a start state (t, x, p) of the general tracer, whatever its slicing."""
        m = self.m; x, p = y[:, 1:4], y[:, 5:8]; rho = np.linalg.norm(x, axis=1); n = x / rho[:, None]; z = n[:, 2]; c = m.P[0]
        E = -y[:, 4]; L = x[:, 0] * p[:, 1] - x[:, 1] * p[:, 0]; r = rho - c / rho
        LL = rho**2 * (p**2).sum(1) - (x * p).sum(1)**2; s2 = np.maximum(1 - z * z, 1e-30)
        a3, a4, xi = self.polar; Pt = 1 - z * (a3 + a4 * z); y_ = self.a + 2 * self.nut / (1 + z)
        K = Pt * LL + y_**2 * s2 / Pt * E * E - 2 * y_ * xi / Pt * E * L + (xi * xi - Pt * Pt) / (Pt * s2) * L * L
        q = (x * p).sum(1) / rho; C = np.array([S.coef(m.kind, m.P, m.tab, complex(a), complex(b), 1.) for a, b in zip(rho, z)]).real
        rdot_n = C[:, 3] * q + C[:, 4] * E + C[:, 5] * L; ndot = C[:, 6, None] * (rho[:, None]**2 * p - (x * p).sum(1)[:, None] * x) / rho[:, None]
        w = (C[:, 1] * E + C[:, 2] * L + q * C[:, 5])[:, None]; ndot = ndot + w * np.stack([-n[:, 1], n[:, 0], 0 * z], -1)
        sig = Pt / C[:, 6]  # Mino time runs as d(affine)/Sigma
        return E, L, K, r, rdot_n * (1 + c / rho**2) * sig, n, ndot * sig[:, None]


class Rays:
    """Vectorised fourth-order Nystrom, three evaluations a step, in whatever float type `dtype` names."""

    def __init__(self, m, Y, N=20, dtype=np.float64):
        f = self.f = Family(m); t = self.t = dtype; E, L, K, r, dr, n, _ = f.constants(Y); self.n0 = n
        s = np.sign(E); E1 = np.abs(E); L, K = L / E, K / E**2; dr = dr / E1; self.sgn = s  # p_t > 0 for backward rays: E = -1
        # direction derivative from constants of motion: n' = zdot part + axial part
        z = n[:, 2]; a3, a4, xi = f.polar; a, l = f.a, f.nut; self.L = L.astype(t); self.K = K.astype(t)
        # with E -> 1 the overall sign of the ray is carried by s
        poly = np.polynomial.polynomial; B = lambda zz: a * (1 - zz**2) + 2 * l * (1 - zz) - xi * L  # (chi E - xi L), north gauge
        self.J0 = (-(B(1.) + B(-1.)) / 2); self.J1 = -(B(1.) - B(-1.)) / 2  # J(z) = J0 + J1 z agrees with -B at both poles
        # -B = J - a (1 - z^2);   Z = (1 - z^2) Pt K - B^2;   Q = (Z + J^2)/(1 - z^2) = Pt K + 2 a J - a^2 (1 - z^2)
        self.q0 = K + 2 * a * self.J0 - a * a; self.q1 = -a3 * K + 2 * a * self.J1; self.q2 = -a4 * K + a * a
        Ku = f.F[None, :] - 0; w = max(len(f.F), len(f.W)); F = np.zeros(w); F[:len(f.F)] = f.F; W = np.zeros(w); W[:len(f.W)] = f.W
        k = F[None] - L[:, None] * W[None]; U = np.zeros((len(L), 2 * w - 1))
        for i in range(w):
            for j in range(w): U[:, i + j] += k[:, i] * k[:, j]
        D = f.D; M = np.zeros((len(L), max(2 * w - 1, 5))); M[:, :2 * w - 1] = U; M[:, :5] -= K[:, None] * D[None]
        U = np.stack([np.convolve(x, f.A5) for x in M]) if len(f.A5) > 1 else M
        self.U = U; g = U * np.arange(U.shape[1]) / 2; self.g = g[:, 1:].astype(t)  # u'' polynomial
        self.k = k.astype(t); self.Wp = W.astype(t); self.Dp = D.astype(t)
        zz = np.maximum(1 - z * z, 1e-300); Jz = self.J0 + self.J1 * z; e = np.stack([-n[:, 1], n[:, 0], 0 * z], -1) / zz[:, None]
        zd = self._zdot(Y, f, n) ; nd = zd[:, None] * (np.array([0, 0, 1.]) - z[:, None] * n) / zz[:, None] + (s * Jz)[:, None] * e
        self.u = (1 / r).astype(t); self.v = (-dr / r**2).astype(t); self.n = n.astype(t); self.m_ = nd.astype(t)
        for x in ('q0', 'q1', 'q2', 'J0', 'J1'): setattr(self, x, getattr(self, x).astype(t))
        self.s = s.astype(t); self.phi = np.zeros(len(L), t); self.N = N; self.steps = np.zeros(len(L), int); self.m = m
        h = m.horizons(); h = h[1:] if m.kind == S.PD and m.P[6] < 0 else h; self.uh = t(1 / h[0]) if h else t(50.)
        import trace; self.az = trace.azimuth_offset(m, np.linalg.norm(Y[0, 1:4]))

    def _zdot(self, Y, f, n):
        E, L, K, r, dr, n, nd = f.constants(Y); return nd[:, 2] / np.abs(E)

    def acc(self, u, n, m, i):
        g = self.g[i]; fu = g[:, -1]
        for j in range(g.shape[1] - 2, -1, -1): fu = fu * u + g[:, j]
        z = n[:, 2]; q = self.q0[i] + z * (self.q1[i] + z * self.q2[i]); hq = self.q1[i] / 2 + z * self.q2[i]
        fn = -(q + hq * z)[:, None] * n; fn[:, 2] += hq
        if self.nutty: fn = fn - (self.s[i] * self.J1[i])[:, None] * np.cross(n, m).astype(self.t)
        return fu, fn

    def rate(self, u, z, i):
        """Azimuth beyond the pole part, divided by u^0: W k/Delta - (phi of the polar part that J leaves out)."""
        p = self.f; d = self.Dp[-1]; k = self.k[i][:, -1]; w = self.Wp[-1]
        for j in range(len(self.Dp) - 2, -1, -1): d = d * u + self.Dp[j]
        for j in range(self.k.shape[1] - 2, -1, -1): k = k * u + self.k[i][:, j]; w = w * u + self.Wp[j]
        a3, a4, xi = p.polar; Pt = 1 - z * (a3 + a4 * z)
        if a3 == 0 and a4 == 0: pol = -self.t(p.a)
        else:
            # [-xi B/Pt - J]/(1 - z^2) with -B = J - a s2: = (J (xi - Pt)/s2 - xi a)/Pt, and (xi - Pt)/s2 = -a4 when a3 = 0
            J = self.J0[i] + self.J1[i] * z; pol = (J * self.t(-a4) - self.t(xi * p.a)) / Pt if a3 == 0 else \
                (J * (xi - Pt) / np.maximum(1 - z * z, self.t(1e-9)) - self.t(xi * p.a)) / Pt
        return self.s[i] * (k * w / d + pol)  # k ~ u^0.., W ~ u^2.., Delta u^4 ~ u^2..: ratio finite at u = 0 after /u^2

    def run(self, max_steps=3000):
        t = self.t; self.nutty = bool(self.f.nut); i = np.arange(len(self.u)); self.cap = np.zeros(len(i), bool); out = np.zeros((len(i), 3), t); half = t(.5)
        size = np.abs(self.g).astype(t); qs = np.abs(self.K) + self.L**2
        lead = [j for j in range(len(self.Dp)) if self.Dp[j] != 0][0]; self.done = np.zeros(len(i), bool)
        for _ in range(max_steps):
            u, v, n, m = self.u[i], self.v[i], self.n[i], self.m_[i]
            f1, g1 = self.acc(u, n, m, i)
            c = np.zeros_like(u); up = np.maximum(u, 0)
            for j in range(size.shape[1] - 1, 1, -1): c = c * up + size[i, j] * t(j)
            c = c * up  # d(force)/du beyond the linear term
            h = t(2 / self.N) / np.sqrt(1 + half * half * qs[i] * t(.5) + t(.75) * c); H = h[:, None]
            m2 = m + H * half * g1
            f2, g2 = self.acc(u + h * half * v + h * h / 8 * f1, n + H * half * m + H * H / 8 * g1, m2, i)
            if self.nutty: _, g2b = self.acc(u + h * half * v + h * h / 8 * f1, n + H * half * m + H * H / 8 * g1, m + H * half * g2, i); g2, gm = (g2 + g2b) / 2, g2b
            ua, na = u + h * v + h * h * half * f2, n + H * m + H * H * half * (g2 if not self.nutty else gm)
            f3, g3 = self.acc(ua, na, m + H * (g2 if not self.nutty else gm), i)
            u1 = u + h * v + h * h / 6 * (f1 + 2 * f2); v1 = v + h / 6 * (f1 + 4 * f2 + f3)
            n1 = n + H * m + H * H / 6 * (g1 + 2 * g2); m1 = m + H / 6 * (g1 + 4 * g2 + g3)
            um = u + h * half * v + h * h / 8 * f1; zm = (n + H * half * m + H * H / 8 * g1)[:, 2]
            esc = (u1 <= 0) & (v1 < 0); cap = u1 >= self.uh * t(1 - 1e-6); w = np.ones_like(h)
            if esc.any():
                x = h[esc] * u[esc] / np.maximum(u[esc] - u1[esc], t(1e-30))
                for _ in range(4):
                    a, b, c1 = u[esc], v[esc], f1[esc]; e = (f2 - f1)[esc] / h[esc]
                    x = x - (a + x * (b + x * (c1 / 2 + x * e / 3))) / (b + x * (c1 + x * e))
                w[esc] = x / h[esc]
            with np.errstate(all='ignore'):
                safe = np.maximum(np.minimum(u1, self.uh * t(.9999)), 0); us = np.minimum(np.maximum(um, 0), self.uh * t(.9999))
                if esc.any(): us = np.where(esc, u + w * h * half * v + (w * h)**2 / 8 * f1, us); safe = np.where(esc, 0, safe)
                eps = t(1e-12 if t is np.float64 else 1e-6)
                p1, p2, p3 = (self.rate(np.maximum(q, eps), zq, i) for q, zq in ((u, n[:, 2]), (us, zm), (safe, n1[:, 2])))
            self.phi[i] += np.where(cap, 0, w * h / 6 * (p1 + 4 * p2 + p3))
            if esc.any():
                e = np.nonzero(esc)[0]; X = w[e][:, None]; hh = H[e]; y0, d0, y1, d1 = n[e], m[e], n1[e], m1[e]
                ne = y0 + X * (hh * d0 + X * (3 * (y1 - y0) - hh * (2 * d0 + d1) + X * (2 * (y0 - y1) + hh * (d0 + d1))))
                out[i[e]] = ne; self.done[i[e]] = True
            self.cap[i[cap]] = True; self.steps[i] += 1
            self.u[i], self.v[i], self.n[i], self.m_[i] = u1, v1, n1, m1; i = i[~(esc | cap)]
            if not i.size: break
        p = self.phi - t(self.az); c, s = np.cos(p), np.sin(p); self.dir = np.stack([c * out[:, 0] - s * out[:, 1], s * out[:, 0] + c * out[:, 1], out[:, 2]], -1)
        self.dir = (self.dir / np.maximum(np.linalg.norm(self.dir, axis=1, keepdims=True), 1e-30)).astype(t); return self
