"""python3 -m unittest discover tests   (from the jets-nuclei folder). Known limits and conservation rules."""
import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from math import gamma, pi, sqrt
import synch as Y, noise as Q, field as F, sources as S


class Synchrotron(unittest.TestCase):
    def test_kernel_peak(self): self.assertAlmostEqual(Y.F.max(), .918, 3); self.assertAlmostEqual(Y.X[Y.F.argmax()], .286, 2)

    def test_power_law(self):  # Rybicki and Lightman eq. 6.36
        p, B, n = 2.4, 1e-5, 1e9; q, m, c = Y.E_, Y.ME, Y.C; a = sqrt(3) * q**3 * B / (m * c * c * (p + 1)) * gamma(p / 4 + 19 / 12) * gamma(p / 4 - 1 / 12) * (2 * pi * n * m * c / (3 * q * B))**(-(p - 1) / 2) / (4 * pi)
        self.assertAlmostEqual(Y.j_nu(np.array([n]), B, 1., p)[0] / a, 1, 2)

    def test_polarised_share(self): self.assertAlmostEqual(Y.pol_fraction(2.4), .718, 3)
    def test_cmb_field(self): self.assertAlmostEqual(Y.b_cmb() * 1e6, 3.24, 2); self.assertAlmostEqual(Y.b_cmb(1) / Y.b_cmb(), 4, 6)

    def test_ageing(self):  # nothing lost far below the break, everything far above
        x, a = Y.age_table(2.4); self.assertGreater(np.interp(-5, x, a), .98); self.assertLess(np.interp(1.5, x, a), 1e-6); self.assertTrue((np.diff(a) <= 1e-9).all())

    def test_break_formula(self):  # the usual 1590 formula against gamma(t) and nu_c
        b, t = 1e-5, 20.; g = Y.break_gamma(t * 3.156e13, b); nu = Y.nu_c(g, b) / 1e9; f = (1590 * sqrt(10) / ((100 + 3.24**2) * t))**2; self.assertLess(abs(np.log(nu / f)), .5)

    def test_inverse_compton_ratio(self):  # synchrotron : inverse Compton power = field energy : CMB energy, for one electron energy band
        p, b = 2.4, 1e-5; g = np.array([3e3, 6e3]); lo = 4e-4 * g**2; xs = np.geomspace(1e14, 1e20, 200); ic = np.trapezoid(Y.ic_cmb(xs, 1., p) * xs, np.log(xs)); ns = xs * 0 + np.geomspace(1e14, 1e20, 200) * Y.nu_c(1, b) / (1.2 * 2.82 * Y.KB * Y.TCMB / Y.H * 4 / 3); sy = np.trapezoid(Y.j_nu(ns, b * .816, 1., p) * ns, np.log(ns)); r = sy / ic / (b * b / (8 * pi) / 4.17e-13); self.assertLess(abs(np.log(r)), .5)

    def test_equipartition(self): b, k = Y.b_equipartition(1e-35, 1.4e9, 2.4); self.assertAlmostEqual(np.log10(Y.j_nu(np.array([1.4e9]), .8 * b, k, 2.4, 100., 1e6)[0]), -35, 3)


class Noise(unittest.TestCase):
    P = np.random.default_rng(2).uniform(-20, 20, (400, 3))

    def test_gradients(self):
        e = 1e-5
        for p in self.P[:60]:
            a = Q.gnoise3(*p, 7)
            for k in range(3): d = np.eye(3)[k] * e; u, v = Q.gnoise3(*(p + d), 7), Q.gnoise3(*(p - d), 7); [self.assertAlmostEqual((u[4 * m] - v[4 * m]) / (2 * e), a[4 * m + 1 + k], 5) for m in range(3)]

    def test_no_divergence(self):
        """div B of the warped flux tubes against the size of its own derivatives."""
        def B(p): w = Q.warp(*p, 9, .7); b = Q.tubes(w[0], w[1], w[2], 4, .3, .3, 1.3); return np.array(F.pull(w, 3, *b))
        e = 2e-5; dv = []; sz = []
        for p in self.P: J = np.array([(B(p + np.eye(3)[k] * e) - B(p - np.eye(3)[k] * e)) / (2 * e) for k in range(3)]); dv.append(np.trace(J)); sz.append(np.abs(J).sum())
        self.assertLess(np.abs(dv).sum() / np.sum(sz), 2e-3)

    def test_same_seed_same_field(self): self.assertEqual(Q.gnoise(1.3, 4.1, -2.2, 5), Q.gnoise(1.3, 4.1, -2.2, 5))


def plain(spine=0., **k):
    z = np.linspace(-6, 6, 120); p = np.stack([0 * z, 0 * z, z], 1); return F.tube(p, 1., 1., spine=spine, sheath=spine, soft=.05, bp=1., flat=0., clump=0., a=(0., 0., 0.), edge_noise=0., edge_b=0., step=.02, **k)


class Tubes(unittest.TestCase):
    def flux(self, tb, w=300, h=150, half=8., eye=(100, 0, 0), up=(0, 0, 1), **k): im = F.render(tb, w, h, eye, (0, 0, 0), half=half, up=up, ss=1, **k); return im[..., 0].sum() * (2 * half / w)**2, im

    def test_cylinder_light(self):  # uniform field and gas: light = volume, chord = diameter
        f, im = self.flux([plain()], up=(0, 1, 0)); self.assertAlmostEqual(f / (pi * 12), 1, 1); self.assertAlmostEqual(im[70:80, 150, 0].mean() / 2, 1, 1)

    def test_beaming(self):  # steady jet: (approaching / receding) = [(1+b mu)/(1-b mu)]^(2+alpha), times the shift of the field angle
        mu, b = np.cos(pi / 4), .6; a, _ = self.flux([plain(b)], eye=(100, 0, 100), up=(0, 1, 0)); c, _ = self.flux([plain(-b)], eye=(100, 0, 100), up=(0, 1, 0)); d = (1 + b * mu) / (1 - b * mu); self.assertAlmostEqual(a / c / d**(2.7 + 1.7), 1, 1)

    def test_light_kept_at_every_zoom(self):
        tb = S.plume(1); a, _ = self.flux(tb, 800, 400, 80.); b, _ = self.flux(tb, 100, 50, 80.); c, _ = self.flux(tb, 400, 200, 240.); self.assertLess(abs(np.log(b / a)), .2); self.assertLess(abs(np.log(c / a)), .2)

    def test_ordered_field_polarisation(self):  # field along z, seen from the side: vector perpendicular to it, full share
        _, im = self.flux([plain()]); i = im[75, 150]; self.assertAlmostEqual(np.hypot(i[4], i[5]) / i[0], 1, 2); self.assertGreater(i[4], 0)  # Q > 0: electric vector across the page

    def test_no_jump_in_time(self):  # finite-life patches: small steps in time change the picture a little, never suddenly
        z = np.linspace(-6, 6, 120); p = np.stack([0 * z, 0 * z, z], 1); tb = [F.tube(p, 1., 1., life=1., vp=1.)]; k = dict(half=7., ss=1); im = [F.render(tb, 120, 60, (100, 0, 0), (0, 0, 0), t=t, **k)[..., 0] for t in np.arange(.4, .6, .02)]; d = [np.abs(b - a).mean() / a.mean() for a, b in zip(im, im[1:])]; self.assertLess(max(d), 2.2 * np.median(d))


class Handover(unittest.TestCase):
    def test_line_has_the_light_of_the_tube(self):
        import handover as Hd; tb = S.stream(2, .02); T, N, P, H = F.pack(tb); at = F.table(2.24); eye = F.unit((1., 0, .3)); L = Hd.line_light(T[0], N[0], P[0], H[0], at, eye, np.array([1.])).sum(); im = F.render(tb, 400, 200, eye * 50 + np.array([0, 0, 1.2]), (0, 0, 1.2), half=1.5, up=(0, 1, 0), nus=(1.,), ss=1, p=2.24); self.assertLess(abs(np.log(im[..., 0].sum() * (3 / 400)**2 / L)), .04)


class Hole(unittest.TestCase):
    def test_shadow(self):  # critical impact parameter sqrt(27)
        import base as B; q = B.JET.copy(); m, _ = B.view(200, 200, 2000., 90., 8., ss=1, Q=q, rmax=20.); dark = m[..., 3].reshape(200, 200) > 5; r = np.sqrt(dark.sum() * (16 / 200)**2 / pi); self.assertAlmostEqual(r / sqrt(27), 1, 1)

    def test_no_seam(self):
        import base as B; v = np.array([B.gas(1e-4 * np.cos(a), 1e-4 * np.sin(a), 30., 0., B.JET) for a in np.linspace(0, 6, 9)]); self.assertLess(np.ptp(v[:, 0]) / v[:, 0].mean(), .02); self.assertLess(np.ptp(v[:, 1:], 0).max(), 1e-3)


class Nucleus(unittest.TestCase):
    def test_clumpy_escape(self):  # clear along the axis, blocked in the plane, widely scattered between
        import nucleus as N; Q_ = np.array([.4, 55., np.radians(48.), .16, 1., 3.]); o = N.table(Q_, .12, 13.6, 100, 60, 90, 0.)[..., -1]; mid = np.median(o, 0); self.assertLess(mid[-2], 2.); self.assertGreater(mid[30], 30.); s = np.log10(np.percentile(o[:, 38:44], 95) / np.percentile(o[:, 38:44], 5)); self.assertGreater(s, .8)


if __name__ == '__main__': unittest.main()
