"""The general tracer: conserved quantities, exact deflections and shadows, limits, two coordinate systems."""
import math, unittest
import numpy as np
from tests import path
import spacetimes as S, trace as T, orbits as O, fast as F


def fan(m, r=60., inc=1.2, n=300, w=12, tol=1e-10, seed=0, **k):
    a, b = np.random.default_rng(seed).uniform(-w, w, (2, n)); d = np.stack([-np.ones(n), -b / r, a / r], -1); d /= np.linalg.norm(d, axis=1)[:, None]
    Y = T.launch(m, T.place(m, r, inc), d, **k); return Y, T.trace(m, Y, tol, sky=1e5 if m.flat else 40.)


def compare(self, A, B, tol, n=300):
    ok = (A.status == 0) & (B.status == 0); self.assertLessEqual((A.status != B.status).sum(), 0); self.assertGreater(ok.sum(), n / 3)
    e = np.linalg.norm(A.dir - B.dir, axis=1)[ok]; self.assertLess(np.quantile(e, .98), tol)


def shadow_edge(m, r, ang, inc=math.pi / 2, hi=.5, **k):
    """Half-angle of the dark region along a screen direction, by bisection."""
    x = T.place(m, r, inc); lo = np.zeros(len(ang)); hi = np.full(len(ang), hi)
    for _ in range(36):
        t = (lo + hi) / 2; d = np.stack([-np.cos(t), -np.sin(t) * np.sin(ang), np.sin(t) * np.cos(ang)], -1)
        c = T.trace(m, T.launch(m, x, d, **k), 1e-10, sky=1e4 if m.flat else None).status == 1; lo, hi = np.where(c, t, lo), np.where(c, hi, t)
    return (lo + hi) / 2


ALL = [S.minkowski(), S.kerr(.9), S.pd_record(1, .6, .6), S.pd_record(1, .5, Lam=1e-3), S.pd_record(1, .6, l=.4), S.pd_record(1, .5, acc=.01),
       S.bardeen(.6, .3), S.hayward(.6, .3), S.kerr_sen(.5, .8), S.johannsen(.7, 2, 1, 1, 2), S.johannsen_psaltis(.5, 2.), S.krz(.5, .3, .1, 0, .2, 0),
       S.quasi_kerr(.3, .3), S.jnw(.8), S.halo_hole(10, 100), S.melvin(.03), S.wormhole(1., .5, .2), S.kerr_schild(.9),
       S.weak([[0, 0, 0, .6], [6, 0, 0, .4]]), S.majumdar_papapetrou([[0, 0, 0, .5], [4, 0, 0, .5]]), S.vaidya(1, 1.3, -40, 10), S.binary(d=12.)]


class Conserved(unittest.TestCase):
    def test_every_metric(self):
        for m in ALL:
            Y, R = fan(m, r=30., n=60, w=14); ok = np.isin(R.status, (0, 2)); self.assertGreater(ok.sum(), 10, m.name)
            for y0, y, sg in zip(Y[ok], R.y[ok], R.sg[ok]):
                p2 = (y[5:]**2).sum() + y[4]**2
                self.assertLess(abs(T.hamiltonian(m.kind, m.P, m.tab, y, sg)) / p2, 3e-6 if m.kind == S.BINARY else 1e-6, m.name)
                if m.kind not in (S.VAIDYA, S.BINARY): self.assertLess(abs(y[4] / y0[4] - 1), 1e-8, m.name)
                L = lambda y: y[1] * y[6] - y[2] * y[5]
                if m.kind < 20 and not m.P[8] or m.kind == S.KERRSCHILD: self.assertLess(abs(L(y) - L(y0)), 2e-6 * (1 + abs(L(y0))), m.name)

    def test_carter(self):
        for m in (S.kerr(.9), S.pd_record(1, .6, .6), S.kerr_sen(.5, .8), S.johannsen(.7, 2, 1, 1, 2)):
            Y, R = fan(m, n=80); f = F.Family(m); ok = R.status == 0; a, b = f.constants(Y[ok])[2], f.constants(R.y[ok])[2]
            self.assertLess(np.abs(b / a - 1).max(), 1e-5, m.name)
        # and it is NOT conserved where the metric does not separate
        m = S.quasi_kerr(.3, .5); k = S.kerr(.3).with_chart(0.); Y, R = fan(m, n=80); f = F.Family(k); ok = R.status == 0
        self.assertGreater(np.abs(f.constants(R.y[ok])[2] / f.constants(Y[ok])[2] - 1).max(), 1e-3)


class Exact(unittest.TestCase):
    def bend(self, m, b, far=1e5, **k):
        """Total bend in the equator of a ray with impact b, both ends at `far`."""
        x = np.array([far, 0, 0.]); Y = T.launch(m, x, [[-math.sqrt(1 - (b / far)**2), 0, b / far]], **k)
        L = Y[0, 1] * Y[0, 6] / Y[0, 4]; Y = T.launch(m, x, [[-math.sqrt(1 - (b * b / L / far)**2), 0, b * b / L / far]], **k)
        R = T.trace(m, Y, 1e-12, sky=far); d0 = Y[0, 5:7]; v = R.dir[0]; return R, abs(math.atan2(v[1], -v[0])) + b / far  # the ray starts tilted by b/far

    def test_schwarzschild_deflection(self):
        # exact quadrature value for b = 10 from infinity: 0.590396 (black-holes.md 3.1)
        R, a = self.bend(S.schwarzschild(), 10.); self.assertAlmostEqual(abs(a) - 0, .590396, delta=2e-6)

    def test_weak_field(self):
        for b in (300., 1000.): R, a = self.bend(S.schwarzschild(), b, 1e6); self.assertAlmostEqual(abs(a) / (4 / b + 15 * math.pi / 4 / b**2 + 128 / 3 / b**3), 1, delta=5e-6)

    def test_far_kick(self):
        """The hand-over rule: 4/b + (15 pi/4 -+ 4 a - 3 pi Q^2/4)/b^2, minus for light going round with the spin."""
        a, Q, b = .8, .5, 400.; m = S.pd_record(1, a, Q)
        for s in (1, -1):  # b > 0 in bend() has positive azimuthal momentum of the backward ray: the photon goes the other way
            x = np.array([1e6, 0, 0.]); R, c = self.bend(m, s * b, 1e6); c = abs(math.atan2(R.dir[0][1], -R.dir[0][0])) + b / 1e6
            k = 4 / b + (15 * math.pi / 4 + s * 4 * a - .75 * math.pi * Q * Q) / b**2; self.assertLess(abs(c - k) * b**2, .25)  # the next term is of order 60/b

    def test_measured_kick(self):
        for m, second, spin in ((S.schwarzschild(), 15 * math.pi / 4, 0), (S.kerr(.9), 15 * math.pi / 4, 3.6), (S.pd_record(1, .5, .8), 15 * math.pi / 4 - .48 * math.pi, 2.), (S.wormhole(1.), math.pi / 4, 0)):
            k = T.far_kick(m); self.assertAlmostEqual(k[1], second, delta=.03); self.assertAlmostEqual(k[2], spin, delta=.03)

    def test_ellis_wormhole_deflection(self):  # massless: bend = 2 K(k) - pi with k = throat/b
        b, th = 4., 1.; k = th / b; t = (np.arange(4000) + .5) / 4000 * math.pi / 2; K = np.mean(1 / np.sqrt(1 - (k * np.sin(t))**2)) * math.pi / 2
        R, a = self.bend(S.wormhole(th), b); self.assertAlmostEqual(abs(a), 2 * K - math.pi, delta=2e-6)

    def test_ellis_wormhole_mouth(self):  # rays with b below the throat radius go through
        m = S.wormhole(1.); x = T.place(m, 40., math.pi / 2); R_ = math.hypot(40, 1)
        for b, s in ((.99, T.FARSKY), (1.01, T.ESCAPED)): self.assertEqual(T.trace(m, T.launch(m, x, [[-math.sqrt(1 - (b / R_)**2), 0, b / R_]])).status[0], s)

    def test_shadow_static(self):  # sin^2 = 27 (1 - 2/r - Lam r^2/3)/((1 - 9 Lam) r^2), Q: b^2 = r_c^2/f
        for m, r in ((S.schwarzschild(), 15.), (S.pd_record(1, Lam=2e-3), 15.), (S.pd_record(1, Q=.9), 15.), (S.jnw(.8), 15.)):
            g = m.cov(r).real; rc = O.light_rings(m)[0]; b = O.critical_impact(m, rc); s = b * math.sqrt(-g[0] / g[2])
            self.assertLess(np.abs(np.sin(shadow_edge(m, r, np.array([0., 1., 2.5]))) - s).max(), 1e-7, m.name)

    def test_shadow_kerr(self):  # equatorial edges from L/E of the light rings, for the zero-angular-momentum viewer
        for m in (S.kerr(.9), S.pd_record(1, .6, .6), S.kerr_sen(.5, .8), S.johannsen(.7, 2, 1, 1, 2)):
            r = 1000.; e = shadow_edge(m, r, np.array([0., math.pi]), hi=.02, frame='zamo'); g = m.cov(r).real; w = -g[1] / g[2]; N = math.sqrt(-(g[0] + w * g[1]))
            for ang, s in zip(e, (-1, 1)):  # light seen on the right (+phi side) goes round against the spin
                b = s * O.critical_impact(m, O.light_rings(m, s)[0], s); q = N * abs(b) / math.sqrt(g[2]) / (1 - w * b)
                self.assertLess(abs(math.sin(ang) - q) * r, 1e-4, m.name)

    def test_shadow_melvin_and_bardeen(self):
        for m in (S.bardeen(.6), S.hayward(.6), S.halo_hole(10, 100)):
            r = 20.; g = m.cov(r).real; b = O.critical_impact(m, O.light_rings(m)[0]); self.assertLess(abs(math.sin(shadow_edge(m, r, np.array([0.]))[0]) - b * math.sqrt(-g[0] / g[2])), 1e-7)


class Coordinates(unittest.TestCase):
    def test_slicings_agree(self):
        """Boyer-Lindquist against the past-horizon form, for every family that has both."""
        for m in (S.kerr(.9), S.pd_record(1, .6, .6), S.bardeen(.6, .3), S.kerr_sen(.5, .8), S.johannsen(.7, 2, 1, 1, 2), S.halo_hole(10, 100), S.jnw(.8)):
            a, b = fan(m)[1], fan(m.with_chart(0.))[1]; compare(self, a, b, 1e-7)

    def test_kerr_schild_cartesian(self):  # different code, different coordinates, no shared formula
        a, b = fan(S.kerr(.9))[1], fan(S.kerr_schild(.9))[1]; compare(self, a, b, 1e-6)

    def test_folded_sheet(self):
        a, b = fan(S.kerr(.9))[1], fan(S.kerr(.9).with_sheet(.05))[1]; compare(self, a, b, 1e-7)

    def test_superposition_with_one_hole(self): compare(self, fan(S.schwarzschild())[1], fan(S.binary(m1=1., m2=0.))[1], 1e-6)

    def test_leave(self):  # position and direction handed back to the march do not depend on the slicing
        m = S.kerr(.9); d = np.array([[-1, .1, .2]]) / math.sqrt(1.05); o = [T.leave(k, T.launch(k, T.place(k, 60., 1.2), d)[0]) for k in (m, m.with_chart(0.))]
        self.assertLess(max(np.abs(o[0][i] - o[1][i]).max() for i in range(3)), 1e-10)

    def test_isotropic(self):  # radius differs: r = R (1 + 1/2R)^2
        m, k = S.schwarzschild(), S.weak([[0, 0, 0, 1.]]); r = 40.; R = (r - 1 + math.sqrt(r * r - 2 * r)) / 2; d = [[-1, .02, .2]]; d = np.array(d) / np.linalg.norm(d)
        a = T.trace(m, T.launch(m, T.place(m, r, 1.2), d), 1e-11); b = T.trace(k, T.launch(k, R * T.place(m, r, 1.2) / r, d), 1e-11)
        self.assertLess(np.abs(a.dir - b.dir).max(), 1e-7)

    def test_frequency_ratio(self):  # static camera at r sees the distant sky blue by 1/sqrt(1 - 2/r); gas on a ring by the exact form
        m = S.schwarzschild(); Y, R = fan(m, r=10.); self.assertLess(np.abs(1 / Y[:, 4] - 1 / math.sqrt(1 - .2)).max(), 1e-12)


class Limits(unittest.TestCase):
    def test_extra_parameters_to_zero(self):
        k = fan(S.kerr(.6), n=120)[1]; z = fan(S.schwarzschild(), n=120)[1]; e = 1e-9
        for m in (S.pd_record(1, .6, e, l=e, acc=0.), S.bardeen(e, .6), S.hayward(e, .6), S.kerr_sen(.6, e), S.johannsen(.6, e, e, e, e),
                  S.johannsen_psaltis(.6, e), S.krz(.6, e, e, e, e, e)):
            with self.subTest(m.name, P=m.P.tolist()): compare(self, k, fan(m, n=120)[1], 2e-6, 120)
        compare(self, fan(S.kerr(.3), n=120)[1], fan(S.quasi_kerr(.3, e), n=120)[1], 2e-6, 120)
        for m in (S.jnw(1 - e), S.halo_hole(e, 100.), S.pd_record(1, e), S.gravastar(2 + 1e-9)):
            R = fan(m, n=120)[1]
            if m.P[2] == S.GRAVASTAR and m.kind == S.STATIC: R.status[R.status != 0] = 1
            compare(self, z, R, 2e-6, 120)
        k = fan(S.kerr(.6), r=30., n=120)[1]; k.dir = k.y[:, 1:4] / np.linalg.norm(k.y[:, 1:4], axis=1)[:, None]  # compared on the far sphere
        for m in (S.pd_record(1, .6, Lam=1e-14), S.pd_record(1, .6, acc=1e-9)):
            m.flat = True; R = fan(m, r=30., n=120)[1]; R.dir = R.y[:, 1:4] / np.linalg.norm(R.y[:, 1:4], axis=1)[:, None]; compare(self, k, R, 2e-4, 120)
        m = S.melvin(1e-9); m.flat = True; compare(self, z, fan(m, n=120)[1], 2e-6, 120)


class Fast(unittest.TestCase):
    def test_fast_form(self):
        for m in (S.schwarzschild(), S.kerr(.9), S.kerr(.998), S.pd_record(1, .6, .6), S.pd_record(1, .6, l=.4), S.pd_record(1, 0, l=.8), S.kerr_sen(.5, .8), S.johannsen(.7, 2, 1, 1, 2)):
            Y, R = fan(m, n=400); f = [F.Rays(m, Y, N).run() for N in (20, 40)]; ok = (R.status == 0) & f[1].done; self.assertEqual(((R.status == 0) != f[1].done).sum(), 0)
            e = [np.median(np.linalg.norm(g.dir - R.dir, axis=1)[ok]) for g in f]; self.assertLess(e[1], 1e-6, m.name); self.assertGreater(e[0] / e[1], 10)

    def test_single_precision(self):
        m = S.kerr(.9); Y, R = fan(m, n=400); a, b = F.Rays(m, Y, 20).run(), F.Rays(m, Y, 20, np.float32).run(); ok = a.done & b.done
        self.assertEqual(b.dir.dtype, np.float32); self.assertLess(np.quantile(np.linalg.norm(a.dir - b.dir, axis=1)[ok], .99), 2e-5)

    def test_baked_table(self):  # a 32 x 8 table of the seven functions stands in for a metric that does not separate
        m = S.krz(.6, .6, 0, 0, .3, 0); Y, R = fan(m, n=300); B = T.trace(S.bake(m, 32, 8, rmin=1.83), Y, 1e-8); compare(self, R, B, 2e-5, 300)

    def test_star_surface(self):  # hits land on the surface, and the apparent radius is R/sqrt(1 - 2/R)
        m = S.schwarzschild(); R0 = 5.; r = 1e4; x = T.place(m, r, 1.2); b = R0 / math.sqrt(1 - 2 / R0)
        d = lambda b: [[-math.sqrt(1 - (b / r)**2), 0, b / r]]; f = lambda b: T.trace(m, T.launch(m, x, d(b * math.sqrt(1 / (1 - 2 / r)) * (1 - 2 / r))), 1e-10, surface=(R0, 0))
        h = f(b * (1 - 1e-4)); self.assertEqual(h.status[0], T.SURFACE); self.assertAlmostEqual(np.linalg.norm(h.y[0, 1:4]), R0, delta=1e-8); self.assertEqual(f(b * (1 + 1e-3)).status[0], T.ESCAPED)

    def test_gas_on_a_ring(self):  # g from (p, u) alone against the closed Kerr form
        m = S.kerr(.9); x = T.place(m, 1e4, 1.); d = T.image_dirs(40, 24, 15., 1e4).reshape(-1, 3); R = T.trace(m, T.launch(m, x, d), 1e-9, disc=(3., 20.)); H = R.hits[:, 0]; ok = H[:, 0] > 0
        r, lam = H[ok, 0], -H[ok, 4] / -H[ok, 3]; w, ut, *_ = np.array([O.circular(m, v) for v in r]).T; g = 1 / (ut * (H[ok, 3] + w * H[ok, 4]))
        om = 1 / (r**1.5 + .9); u = (1 + .9 * r**-1.5) / np.sqrt(1 - 3 / r + 1.8 * r**-1.5); lam = -H[ok, 4] / H[ok, 3]
        self.assertGreater(ok.sum(), 100); self.assertLess(np.abs(g - 1 / (u * (1 - om * lam)) / H[ok, 3]).max(), 1e-6)

    def test_shadow_with_lambda(self):
        m = S.pd_record(1, .5, Lam=1e-3); Y, R = fan(m, r=20., n=400); f = F.Rays(m, Y, 40).run(); self.assertEqual(((R.status == 1) != f.cap).sum(), 0)


if __name__ == '__main__': unittest.main()
