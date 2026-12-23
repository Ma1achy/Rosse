"""Limits the pictures must obey. `python -m unittest discover -s tests` (first run compiles for about a minute)."""
import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import common as C, ns as N, feed as F, wind as W
import neutron, binary as B

EYE = C.eye_table()


class Common(unittest.TestCase):
    def test_noise_statistics(self):
        p = np.random.default_rng(1).uniform(0, 500, (40000, 3)); v = np.array([C.noise(*q, 3) for q in p]); f = np.array([C.fbm(*q, 3, 5, .6) for q in p])
        self.assertAlmostEqual(v.mean(), 0, delta=.02); self.assertAlmostEqual(v.std(), 1, delta=.03); self.assertAlmostEqual(f.std(), 1, delta=.04)

    def test_shearing_noise_never_winds_up_or_fades(self):
        g = np.random.default_rng(2); r = np.exp(g.uniform(-2, 0, 6000)); a = g.uniform(0, 6.28, 6000); sd = []; grad = []
        for t in (0., 7.3, 1e4, 1e6):
            f = lambda q: np.array([C.shear(q[i] * np.cos(a[i]), q[i] * np.sin(a[i]), 0., q[i], 1., t, 2.6, 4, .6, 9, .45) for i in range(6000)])
            v = f(r); sd.append(v.std()); grad.append(np.abs(f(r * 1.002) - v).mean())
        self.assertTrue(max(sd) - min(sd) < .12 and abs(np.mean(sd) - 1) < .12, sd); self.assertLess(max(grad) / min(grad), 1.15, grad)      # as fine after a million units of time as at the start

    def test_shearing_noise_is_continuous_in_time(self):
        big = lambda n: np.abs(np.diff([C.shear(.3, .2, 0., .36, 1., t, 2.6, 4, .6, 9, .45) for t in np.linspace(0, 3, n * 3000 + 1)])).max()
        self.assertAlmostEqual(big(1) / big(20), 20, delta=3)      # a jump would not shrink with the time step (weights are cut at 0.001)

    def test_glare_keeps_light(self):
        k = C.glare_kernel(300, 400); self.assertAlmostEqual(k.sum(), 1, places=10); self.assertGreater(k.min(), 0)

    def test_film_is_monotonic(self):
        g = np.geomspace(1e-4, 50, 200)[:, None].repeat(3, 1); f = C.film(g); self.assertTrue((np.diff(f, axis=0) >= -1e-12).all()); self.assertGreater(f[-1, 0], .99)

    def test_blackbody_table(self):
        for T in (3000., 9000., 1e6): np.testing.assert_allclose(C.light(EYE, T), C.U.rgb_of(C.U.blackbody_xyz(np.array(T))), rtol=.01)


class Star(unittest.TestCase):
    M = 1.4766 * 1.4 / 12

    def test_deflection_matches_the_tested_star_module(self):
        """Edge of the star seen from far off: b = R / sqrt(1 - 2M/R)."""
        c = C.Camera((4000, 0, 0), fov=.045, w=400, h=400); P = N.params(Tp=1e6, Tq=1., kq=0, small=0, ld=0., tilt=0.); im = N.render(c, P, (), EYE, 2)
        r = np.sqrt(((im[..., 1] > .3 * im.max()).sum()) / np.pi) * c.pix * 4000; self.assertAlmostEqual(r, 1 / np.sqrt(1 - 2 * self.M), delta=.006)

    def test_uniform_star_flux(self):
        """Uniform surface seen from afar: light B(gT) times the apparent disc, whatever the bending."""
        c = C.Camera((4000, 0, 0), fov=.045, w=300, h=300); P = N.params(Tp=1e6, Tq=1., kq=0, small=0, ld=0., tilt=0.); im = N.render(c, P, (), EYE, 2)[150, 150, 1]
        t4 = (1. + .12)**.35      # field strength factor at a pole of a pure dipole
        self.assertLess(abs(im / C.light(EYE, 1e6 * np.sqrt(1 - 2 * self.M))[1] - 1), .25)

    def test_doppler_matches_neutron_module(self):
        s = neutron.Star(1.4, 12., 1 / 600.); d = s.doppler(1., np.array([.7])); be = 2 * np.pi * 600 * 1.2e6 / s.red / C.U.C; self.assertAlmostEqual(float(d[0]), np.sqrt(1 - be**2) / (1 - .7 * be), places=6)
        c = C.Camera((4000, 0, 0), fov=.045, w=200, h=200); P = N.params(Tp=1e6, Tq=1., kq=0, small=0, ld=0., tilt=0., spin=600.); im = N.render(c, P, (), EYE, 1)[100, :, 1]; L = im[im > 0]; self.assertGreater(L[3], L[-4])   # spin axis up: the left edge comes toward us

    def test_lens_images_match_weak_field(self):
        r0 = 3000.; (t, s, g), *_ = N.lens_images(self.M, r0); b = .05; th = float(t(b)); self.assertAlmostEqual((th - b) * th * r0 / (4 * self.M), 1, delta=.12)
        self.assertAlmostEqual(float(g(1.0)), 1, delta=.01)

    def test_lens_images_close_up(self):
        """From 6 radii the direct image of a star 60 degrees off the axis lies a little farther out, near 4M/b."""
        for r0 in (3., 6.2, 34.):
            t, s, g = N.lens_images(self.M, r0)[0]; b = 1.9; th = float(t(b)); self.assertTrue(b < th < b + .6, (r0, th)); self.assertTrue(.2 < float(g(b)) < 2)


class Feeding(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.s = F.System(.8, .32, 4., 2.5e17, spots=False, tex=0., shock=0., bulge=0., spray=0., st_tau=0., over=0.)

    def test_disc_light_agrees_with_its_temperature_law(self):
        """Face-on light of the marched disc against sum of B(T_eff) dA, away from the rim."""
        s = self.s; h = 200; rd = s.P[F.IX['rd']]; c = C.Camera((0, 0, 60.), fov=np.degrees(2 * np.arctan(rd / 60)), w=h, h=h, up=(0, 1, 0)); im = s.render(c, 2)[..., 1]
        y, x = np.mgrid[:h, :h]; r = np.hypot(x - h / 2 + .5, y - h / 2 + .5) / (h / 2); m = (r > .15) & (r < .6); T = np.interp(-r[m], -(s.r_cm / s.a / rd), s.Tr); want = np.array([C.light(EYE, t)[1] for t in T]).sum(); self.assertAlmostEqual(im[m].sum() / want, 1.0, delta=.25)

    def test_texture_keeps_mean_flux(self):
        k = np.random.default_rng(0).normal(0, 1, 200000); a = .6 * .17; self.assertAlmostEqual(np.mean((1 + a * k)**4) / (1 + 6 * a * a), 1, delta=.01)

    def test_companion_fills_its_lobe_and_is_shaded(self):
        s = self.s; q = s.q; t = F.donor_hit(1., -3., 0., 0., 1., 0., s.P); y = 3 - t; self.assertAlmostEqual(B.potential(1., y, 0., q), B.potential(s.P[F.IX['xl1']], 0, 0, q), delta=5e-3)
        i = s.share.shape[0] // 2; self.assertLess(s.share[i, 0], .2)          # the disc plane is dark, high latitudes on the facing side see the source
        self.assertGreater(s.share.max(), .95)

    def test_stream_keeps_the_jacobi_energy(self):
        p = B.stream(.4, .1); j = B.jacobi(p, .4); self.assertLess(np.ptp(j), 2e-3)

    def test_empty_space_costs_no_light(self):
        a = F.gas(1.4, 1.2, .8, self.s.P, self.s.Tr, self.s.path, EYE, 1., 0., True); self.assertEqual(a[1], 0)


class Wind(unittest.TestCase):
    def test_sheet_is_where_the_retarded_magnetic_equator_is(self):
        """Along the equator the sheet is crossed twice a turn, half a wavelength (pi light-cylinder radii) apart."""
        r = np.linspace(3, 3 + 2 * np.pi, 4000); mu = np.sin(1.05) * np.cos(0. - r); self.assertEqual(int((np.diff(np.sign(mu)) != 0).sum()), 2)
        j = np.array([W.plasma(q, 0., 0., q, 1., 0., 0., 0., 1.05)[1] * q**1.6 for q in r]); near = np.abs(mu * r) < .06; self.assertGreater(j[near].mean(), 3 * j[np.abs(mu) > .5].mean())

    def test_pattern_repeats_with_the_spin(self):
        a = W.plasma(.5, .2, .1, np.sqrt(.3), 0, 0, 1., 0., 1.05)[0]; b = W.plasma(.5, .2, .1, np.sqrt(.3), 0, 0, 1., 2 * np.pi, 1.05)[0]; self.assertAlmostEqual(a / b, 1, places=6)


if __name__ == '__main__': unittest.main()
