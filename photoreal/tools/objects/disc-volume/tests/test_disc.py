import os, sys, math, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import link, model as M, march as X, swirl as S, units as U, disc as D, rays as R

SMOOTH = dict(sig=(0., 0.), sig_t=0., hump=0., irr=0., tear=0., haze=0.)


def smooth(**k):
    d = M.Disc(**{**dict(m=1e10, lam=.01, a=.7, rout=60.), **SMOOTH, **k}); d.R[:, 3:5] = 0; return d


class Light(unittest.TestCase):
    def test_input_energy(self):
        """Light sent out by both faces, as energy at infinity, is (eta + extra) Mdot c^2, here L_Edd lam."""
        for a, de in ((0., 0.), (.7, 0.), (.7, .01), (.95, .02)):
            r = float(R.isco(a)) + np.geomspace(1e-7, 3e6, 60000); L = M.trap(4 * np.pi * r * M.flux(r, a, 1e8, .1, de) * D.energy(r, a), r) * U.rg(1e8)**2
            self.assertAlmostEqual(L / (.1 * U.EDD * 1e8), 1, 2)

    def test_thin_limit_flux_and_shift(self):
        """A smooth, very flat disc gives the flat-sheet picture: same shift, same brightness g^4 sigma T^4/pi."""
        for a, inc in ((0., 60.), (.7, 75.)):
            d = smooth(a=a, h=.002, feed=None, deta=0., tau=3000.); s = X.Scene(d, band='total', nr=64, npn=4, nq=64)
            cam, (im, tr, dr, rec, cn) = s.shoot(X.orbit_eye(1500., inc), fov=5., w=96, h=60, step=.3, dtau=.1)
            p = cam[2] * 1500; y, x = np.mgrid[0:60, 0:96]; ry, st = D.trace(R.camera_infinity(((x + .5 - 48) * p).ravel(), ((30 - y - .5) * p).ravel(), math.radians(inc), a), a, 40, None, 40., 1)
            hit = (st['hit'][0].reshape(60, 96)) & (rec[..., 0] > R.isco(a) * 1.4) & (rec[..., 0] < 40); g = st['g'][0].reshape(60, 96)
            self.assertGreater(hit.sum(), 700); self.assertLess(np.median(abs(rec[..., 1][hit] / g[hit] - 1)), .004)
            T = D.t_eff(rec[..., 0][hit], a, 1e10, .01); I = rec[..., 1][hit]**4 * U.SIGMA * T**4 / np.pi; self.assertLess(np.median(abs(im[..., 0][hit] / I - 1)), .01)

    def test_deep_body_returns_its_surface_law(self):
        """Face-on and slanted, the marched body gives (1-u+u mu)/(1-u/2)."""
        d = smooth(h=.01, feed=None, deta=0., tau=3000.); d.S[..., 2] = .6; s = X.Scene(d, band='total', nr=64, npn=4, nq=160, Q=8.); out = []
        for inc in (1., 60.):
            cam, (im, tr, dr, rec, cn) = s.shoot(X.orbit_eye(4000., inc), fov=1.6, w=64, h=40, step=.15, dtau=.05); r, g = rec[..., 0], rec[..., 1]; k = (r > 30) & (r < 45); T = np.interp(r[k], np.exp(d.lr), d.T); out.append(np.median(im[..., 0][k] / (g[k]**4 * U.SIGMA * T**4 / np.pi)))
        print('slab against its law', out[0] * .7, out[1] / out[0] / .7); self.assertLess(abs(out[0] * .7 - 1), .03); self.assertLess(abs(out[1] / out[0] / .7 - 1), .04)


    def test_light_that_gets_away(self):
        """Seen from all sides, a flat disc shines a little less than the binding energy it is given: some light falls into the hole, and light that
        returns to the disc is stopped there and not given out again in this test. Never more, and not much less."""
        for a, lo in ((0., .93), (.7, .90)):
            d = smooth(a=a, h=.003, feed=None, deta=0., rout=150.); s = X.Scene(d, band='total', nr=64, npn=4, nq=64); L = 0.; x, w = np.polynomial.legendre.leggauss(8)
            for c, k in zip((x + 1) / 2, w / 2):
                q = 3000.; cam, (im, tr, dr, rec, cn) = s.shoot(X.orbit_eye(q, math.degrees(math.acos(c))), fov=8.5, w=300, h=300, step=.3, dtau=.15, stop=6.); p = cam[2] * q; L += k * 4 * np.pi * im[..., 0].sum() * p * p * U.rg(d.m)**2
            r = np.exp(d.lr); f = U.SIGMA * d.T**4 * D.energy(np.maximum(r, d.ri), a) * (r > d.ri) * (r < d.rout * 1.2); given = M.trap(4 * np.pi * r * r * f, d.lr) * U.rg(d.m)**2; print('spin', a, 'light that gets away', L / given); self.assertLess(L / given, 1.005); self.assertGreater(L / given, lo)

    def test_moving_camera(self):
        """A fast camera sees the hole pushed forwards and the light ahead raised by the exact factor 1/(gamma (1 - beta cos))."""
        d = smooth(h=.01, feed=None, deta=0.); s = X.Scene(d, band='total', nr=64, npn=4, nq=64); e = X.orbit_eye(400., 40.); n = -e / 400.; b = .3
        m = np.array([0., 25., 0.]) - e; m /= np.linalg.norm(m); g = [s.shoot(e, look=m, fov=.02, w=3, h=3, beta=m * v)[1][3][1, 1, 1] for v in (0., b)]; A = [((s.shoot(e, fov=40., w=160, h=160, beta=n * v)[1][3][..., 0]) > 0).sum() for v in (0., b)]
        q = math.sqrt((1 + b) / (1 - b)); print('shift', g[1] / g[0], q, 'area', A[0] / A[1], q * q)
        self.assertLess(abs(g[1] / g[0] / q - 1), .01)
        self.assertLess(abs(A[0] / A[1] / q**2 - 1), .06)


class Turbulence(unittest.TestCase):
    F = M.Disc().F

    def sample(self, t, n=6000, seed=0, foot=0.):
        g = np.random.default_rng(seed); W = np.empty((4, 4)); o = np.empty(4); q = []
        for lr, ph, z in zip(np.log(g.uniform(8, 60, n)), g.uniform(0, 2 * np.pi, n), g.uniform(-3, 3, n)): S.fields(lr, ph, z, t, self.F, foot, W, o); q.append(o.copy())
        return np.array(q)

    def test_mean_and_spread_do_not_change_with_time(self):
        """Early, late and very late, eight moments each. One moment has few large eddies, so its own mean wanders by about 0.1."""
        for t0 in (0., 1e5, 1e9):
            q = np.concatenate([self.sample(t0 + 9e3 * k, 1500, k) for k in range(8)]); m, sd, e = q[:, :3].mean(0), q[:, :3].std(0), np.exp(.6 * q[:, 0] - .18).mean()
            print('t', t0, 'mean', m.round(3), 'spread', sd.round(3), 'mean of exp', e.round(3)); self.assertLess(abs(m).max(), .08); self.assertLess(abs(sd - 1).max(), .08); self.assertLess(abs(e - 1), .06)

    def test_never_winds_up(self):
        """Structure across the orbit is as coarse after 1e9 as at the start."""
        def rough(t):
            W = np.empty((4, 4)); o = np.empty(4); v = []
            for lr in np.linspace(math.log(10), math.log(40), 900): S.fields(lr, 1., .1, t, self.F, 0., W, o); v.append(o[0])
            return np.std(np.diff(v))
        a = [rough(t) for t in (0., 3e3, 1e5, 1e7, 1e9)]; self.assertLess(max(a) / min(a), 1.7)

    def test_smooth_in_time_and_seamless(self):
        W = np.empty((4, 4)); o = np.empty(4)
        def f(t, p): S.fields(3., p, .1, t, self.F, 0., W, o); return o[0]
        P = 2 * np.pi * (math.exp(4.5) + .7); v = np.array([f(1e5 + k * P / 40000, .3) for k in range(40000)]); self.assertLess(abs(np.diff(v)).max(), .12)
        for t in (0., 1e6): self.assertAlmostEqual(f(t, 1e-9), f(t, 2 * np.pi - 1e-9), 4)

    def test_light_steady_over_time(self):
        """Total light of the textured disc at unrelated times: lumps come and go, the sum stays."""
        L = [X.Scene(M.Disc(m=1e10, lam=.01, rout=60., octaves=6), t=t, nr=96, npn=192, nq=40, light=False).shoot(X.orbit_eye(400., 10.), fov=20, w=96, h=96)[1][0].sum() for t in (0., 2e4, 5e6)]
        print('total light by time', np.array(L) / np.mean(L)); self.assertLess(np.ptp(L) / np.mean(L), .15)


    def test_light_does_not_depend_on_seed(self):
        L = [X.Scene(M.Disc(m=1e10, lam=.01, rout=60., octaves=6, seed=k), t=1e4, nr=96, npn=192, nq=48, light=False).shoot(X.orbit_eye(400., 10.), fov=20, w=96, h=96)[1][0].sum() for k in range(4)]
        print('total light by seed', np.array(L) / np.mean(L)); self.assertLess(np.std(L) / np.mean(L), .10)


class Law(unittest.TestCase):
    def test_any_depth_gives_off_its_heat(self):
        """Light of one face over all angles is sigma Teff^4 for a layer of any depth, clear or deep; and the march shows the same, straight down."""
        mu, wm = np.polynomial.legendre.leggauss(24); mu = (mu + 1) / 2; wm = wm / 2; u = .6; full = (1 - u / 3) / (1 - u / 2)
        def beam(t0, m): t = np.concatenate([[0], np.geomspace(1e-5, 1, 1500)]) * min(2 * t0, 60.); c = (t[1:] + t[:-1]) / 2; s = [np.multiply(*(lambda b, l: (b, math.exp(4 * l)))(*X.grey(min(x, 2 * t0 - x), t0, u, .25 / t0))) for x in c]; return float((np.array(s) * (np.exp(-t[:-1] / m) - np.exp(-t[1:] / m))).sum())
        F = {t0: sum(2 * m * w * beam(t0, m) for m, w in zip(mu, wm)) / full for t0 in (.03, .1, .3, 1., 3., 10., 30.)}; print('flux over the law by depth of the mid-plane', {k: round(v, 3) for k, v in F.items()})
        for v in F.values(): self.assertAlmostEqual(v, 1, delta=.15)
        P = np.linspace(0, 3.6, 25)
        for sk in (.05, .1, .2, .35, .5):
            for p in P:
                z = np.linspace(p, 9, 20001); e = M.trap(np.exp([X.lnprof(x, sk) for x in z]), z) / math.exp(X.lnprof(p, sk)); self.assertAlmostEqual(X.over(p, sk) / e, 1, delta=.02)
            self.assertAlmostEqual(X.over(1 - 1e-9, sk) / X.over(1., sk), 1, delta=.015); self.assertAlmostEqual(X.over(2 - 1e-9, sk) / X.over(2., sk), 1, delta=.005); self.assertTrue(np.all(np.diff([X.over(p, sk) for p in P]) < 1e-9))
        bad = []                                                                 # far from the hole, whole rings: shifts cancel to first order, bending is small
        for sk in (.05, .42):
            for tau in (.03, .1, .3, 1., 1.7, 3., 10., 30.):
                d = smooth(h=.01, a=0., feed=None, deta=0., rout=1500., flare=0., skin=(sk, sk), tau=tau * 25); d.S[..., 2] = u; s = X.Scene(d, band='total', nr=64, npn=4, nq=64, light=False)
                for inc in (1., 60.):
                    cam, (im, tr, dr, rec, cn) = s.shoot(X.orbit_eye(40000., inc), fov=2.2, w=80, h=60, step=.15, dtau=.05); m = math.cos(math.radians(inc)); y, x = np.mgrid[0:60, 0:80]; r = np.hypot(x - 39.5, (y - 29.5) / m) * cam[2] * 40000 - 1; k = (r > 430) & (r < 520)
                    T = np.interp(r[k], np.exp(d.lr), d.T); q = np.interp(r[k], np.exp(d.lr), d.tau); law = np.interp(q, *(lambda g: (g, [beam(z, m) for z in g]))(np.geomspace(q.min(), q.max(), 5))); v = (im[..., 0][k] / (U.SIGMA * T**4 / np.pi) / law).mean()
                    print(f'march against the layer: skin {sk} depth {q.mean():.3g} tilt {inc:.0f}: {v:.3f}'); bad += [] if abs(v - 1) < .08 else [(sk, tau, inc, round(float(v), 3))]
        self.assertFalse(bad)

    def test_hero_keeps_its_light(self):
        """Heat pattern moves light about and makes none: each ring of the real hero record, not of an easy one."""
        import shots as S, rings as Q, swirl as SW
        d = M.Disc(**S.DEEP); v = SW._heats(d.F, d.a, 60000); s = d.R[200, 4]; m = np.mean(np.exp(4 * (s * v - d.R[200, 6]))); L = Q.over_law(d); print('mean of T^4', m, 'rings over the law', L)
        self.assertAlmostEqual(m, 1, delta=.05); self.assertGreater(L.mean(), .7); self.assertLess(L.mean(), 1.25)


if __name__ == '__main__': unittest.main()
