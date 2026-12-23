import path, unittest, numpy as np
import single
from multi import *


class T(unittest.TestCase):
    def test_reduces_to_one(self):
        z, e = binary(1e-4, .5); p = track(np.linspace(-2, 2, 200), 0, .2, 1, .3); A, C = magnify(p, z[None], e); np.testing.assert_allclose(A, single.amp(abs(p)), rtol=1e-6)

    def test_counts_and_ray_shooting(self):
        """3 or 5 images; the change happens on the caustic; the sum agrees with blind ray shooting."""
        for s, q, u0, al in ((.7, .4, .07, .5), (1.1, .1, .07, .5), (2.4, .7, .0, .02)):
            z, e = binary(s, q); X, Y = critical(z, e, 4000); p = track(np.linspace(-1.5, 1.5, 3001), 0, u0, 1, al); A, C = magnify(p, z[None], e)
            self.assertTrue(set(C) <= {3, 5}); j = np.where(np.diff(C) != 0)[0]; self.assertGreater(len(j), 0)
            for i in j: self.assertLess(np.abs(Y.ravel() - p[i]).min(), 4e-3)
        z, e = binary(1.1, .1); X, Y = critical(z, e, 4000)
        for zeta, rho, g in ((.1 + .05j, .05, .5), (-.3 + .1j, .03, 0.), (.25 + 0j, .08, .8)):
            a, _ = fill(zeta, rho, g, z, e, rho / 40, X, Y); self.assertLess(abs(a / rays(zeta, rho, g, z, e, 2.4, 5000) - 1), 2e-3)

    def test_triple(self):
        z = np.array([-.5, .6, .2 + .9j]); e = np.array([.7, .25, .05]); p = track(np.linspace(-1.5, 1.5, 1500), 0, .1, 1, .3); A, C = magnify(p, z[None], e)
        self.assertTrue(set(C) <= {4, 6, 8, 10}); X, Y = critical(z, e, 4000)
        for i in (200, 700, 1100):
            if np.abs(Y - p[i]).min() > .03: self.assertLess(abs(fill(p[i], .004, 0., z, e, .0002, X, Y)[0] / A[i] - 1), 3e-3)

    def test_fold_law(self):
        """Just inside a fold the extra pair brightens as 1 / sqrt(distance)."""
        z, e = binary(1., .5); X, Y = critical(z, e, 2000); j = np.argmin(np.abs(Y.ravel() - (.02 + .1j))); y0 = Y.ravel()[j]
        k = [abs(Y.ravel() - y0) < .02]; t = Y.ravel()[k[0]]; d = t[np.argmax(abs(t - y0))] - y0; n = 1j * d / abs(d)
        r = np.zeros(5, complex); f = lambda s: magnify(np.array([y0 + n * s]), z[None], e)
        sg = 1 if f(1e-3)[1][0] > f(-1e-3)[1][0] else -1; base = f(-sg * 1e-4)[0][0]; a = [f(sg * s)[0][0] - base for s in (4e-4, 1e-4)]; self.assertAlmostEqual(a[1] / a[0], 2, 1)

    def test_light_curve_rule(self):
        """The 13-point sum with flooding near caustics against flooding everywhere."""
        z, e = binary(1.1, .05); p = track(np.linspace(-.5, .6, 90), 0, .04, 1, .6); X, Y = critical(z, e, 4000); a = light(p, .01, [0., .6], z, e)
        for b, g in enumerate((0., .6)): t = np.array([fill(q, .01, g, z, e, .01 / 60, X, Y)[0] for q in p]); self.assertLess(np.abs(a[b] / t - 1).max(), 4e-3)

    def test_ogle_2005_blg_390(self):
        """q 7.6e-5, d 1.610, u0 0.359, t_E 11.03 d, t0 31.231 July (published); path angle 2.756 rad (PRIOR). The planet's bump
        must come out on 10 August; peak 3.0."""
        z, e = binary(1.61, 7.6e-5); z = z - z[0]; t = np.arange(8., 12, .02); p = track(t, 0, .359, 11.03, np.pi - 2.756 - np.pi) * -1
        p = ((t / 11.03) + .359j) * np.exp(-1j * (np.pi - 2.756)); a = light(p, .0254, [0.], z, e)[0]; b = single.disc_uniform(abs(p), .0254); d = a / b - 1; i = np.argmax(d)
        self.assertLess(abs(31.231 + t[i] - 31 - 10.), .7); self.assertGreater(d[i], .1); self.assertLess(d[i], .3); self.assertLess(abs(single.amp(.359) - 3.0), .1)

    def test_orbit(self):
        z = orbit(np.linspace(0, 400, 9), 2., 400., 0., .3, .2, .3); self.assertAlmostEqual(abs(z[0] - z[-1]), 0, 10)
