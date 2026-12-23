import path, unittest, numpy as np
from scipy.integrate import quad
from single import *
from units import *


class T(unittest.TestCase):
    def test_formulas(self):
        u = np.geomspace(1e-3, 1e4, 40); np.testing.assert_allclose(1 + excess(u), amp(u), rtol=1e-12)
        a, b, m, n = images(u); np.testing.assert_allclose(m + n, amp(u), rtol=1e-12); np.testing.assert_allclose(m - n, 1, rtol=1e-9)
        np.testing.assert_allclose(a + b, u, rtol=1e-9); np.testing.assert_allclose(a * b, -1, rtol=1e-12)
        np.testing.assert_allclose((a * m + b * n) / (m + n) - u, centroid(u), atol=1e-9)
        v = np.linspace(.5, 3, 20001); self.assertAlmostEqual(v[np.argmax(centroid(v))], 2**.5, 3); self.assertAlmostEqual(centroid(2**.5), 2**.5 / 4, 12)

    def test_exposure(self):
        for u0, t in ((.01, .5), (.3, 2), (2, -7), (1e-3, 30), (1e-6, 1)):
            self.assertAlmostEqual(excess_integral(u0, t), quad(lambda x: excess(np.hypot(u0, x)), 0, t, points=[0, u0], limit=800, epsabs=1e-13)[0], 8)
        # frames of any length add up to the same light
        e = np.array([-3, -1.2, .1, .15, 2.]); s = np.sum((amp_mean(.05, e[:-1], e[1:]) - 1) * np.diff(e)); self.assertAlmostEqual(s, (amp_mean(.05, -3., 2.) - 1) * 5, 12)

    def test_source(self):
        for r in (.01, .1, 1, 5): self.assertAlmostEqual(float(disc_uniform(1e-9, r)) / np.sqrt(1 + 4 / r**2), 1, 8)
        self.assertAlmostEqual(float(disc_uniform(3., 1e-3)) / amp(3.), 1, 6)
        # light darkening conserves light: averaged over all places, uniform and darkened agree
        u = np.linspace(1e-6, 4, 4001); f = lambda a: np.sum((a - amp(u)) * u) * (u[1] - u[0]); self.assertAlmostEqual(f(disc_uniform(u, .5)), f(disc_limb(u, .5, .7)), 3)
        z, b0, b1 = near_table(256); r = .02; u = np.linspace(.001, .15, 60); a = amp(u) * (np.interp(u / r, z, b0) - .5 * np.interp(u / r, z, b1))
        self.assertLess(np.abs(a / disc_limb(u, r, .5) - 1).max(), 2e-3)

    def test_several_sources(self):
        """A pair of stars is the sum of two; a pulsing star keeps its beat; far away the light centre is the plain one."""
        t = np.linspace(-2, 2, 400); w = .2 * np.exp(1j * 9 * t); p = np.stack([t + .1j + w, t + .1j - 2 * w]); f = np.stack([1 + .2 * np.sin(20 * t), .5 + 0 * t])
        L, c = sources(p, f, .3); np.testing.assert_allclose(L, f[0] * amp(abs(p[0])) + .5 * amp(abs(p[1])) + .3); L, c = sources(p + 1e4, f); np.testing.assert_allclose(L, f.sum(0), rtol=1e-6)
        np.testing.assert_allclose(c, (p * f).sum(0) / f.sum(0) + 1e4, atol=2e-4)

    def test_wave(self):
        for w, u in ((200, .3), (60, 1.)):              # fringes average to the ray answer; fringe phase from the two images
            uu = np.linspace(u - .12, u + .12, 241); self.assertAlmostEqual(np.mean([wave_amp(w, v) for v in uu]) / np.mean(amp(uu)), 1, 1)
        for w in (.05, .67, 6.7): self.assertAlmostEqual(wave_amp(w, 0) / wave_cap(w), 1, 9)
        self.assertAlmostEqual(float(wave_w(1e-10, 550)), 6.75, 1)

    def test_scales(self):
        for m, dl, ds, th in ((.3, 6, 8, .32), (10, 4, 8, 3.2), (MEARTH, 6, 8, 1.0e-3), (30, 12, 50, 3.9)): self.assertAlmostEqual(einstein(m, dl, ds)[0] / th, 1, 1)

    def test_ogle_2011_blg_0462(self):
        """Black hole: published mass 7.15, 1.52 kpc, source 5.9 kpc -> 5.50 +- 0.31 mas; t_E 273 d."""
        th, re = einstein(7.15, 1.52, 5.9); self.assertLess(abs(th - 5.5), .31)
