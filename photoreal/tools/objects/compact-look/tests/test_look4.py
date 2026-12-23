"""Limits of the fourth pass. Classes are independent and can run side by side: `python -m unittest tests.test_look4.FireT` and so on."""
import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); os.environ.setdefault('W', '320')
import scenes3 as S
from feed2 import *


class SkinT(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.s = S.nova(st_tau=0., tau=0., spray=0., wind=0.); cls.c = Camera((1., -60., 0.), (1., 0, 0), np.degrees(2 * np.arctan(.45 / 60)), 200, 200)

    def lum(self, skin): self.s.set(skin=skin); return self.s.render(self.c, 2) @ S.D.LUM

    def test_baked_map_gives_the_same_star(self): a, b = self.lum(1.), self.lum(2.); self.assertLess(np.abs(a - b).mean() / a[a > 0].mean(), .02); self.assertAlmostEqual(a.sum() / b.sum(), 1, delta=.005)

    def test_maps_do_not_drop_each_other(self):
        """Building the skin inside maps() once freed the disc's temperature table: the same call twice must give the same picture."""
        self.s.skin = None; a = self.lum(2.); b = self.lum(2.); np.testing.assert_array_equal(a, b)

    def test_heated_side(self): y = self.lum(2.); x = (np.arange(200) - 99.5) / 100 * .45; r = slice(60, 140); near = y[r][:, (x > -.32) & (x < -.22)]; far = y[r][:, (x > .05) & (x < .15)]; self.assertGreater(np.median(near[near > 0]), 1.15 * np.median(far))

    def test_spot_cover(self): f, u = self.s.spots.covered(20000); self.assertTrue(.08 < f < .30, f); self.assertTrue(.1 < u < .4, u)


class FireT(unittest.TestCase):
    @classmethod
    def setUpClass(cls): import star3; cls.N = star3; cls.s = star3.fire(thread=0., twist=0., tilt=0., tiltph=0.)

    def at(self, x): a = arr(x); o = np.zeros((len(x), 2), np.float32); self.N.S3.fire_at(ct.byref(self.s.N), len(x), a[1], o.ctypes.data_as(fp)); return o

    def test_thins_across_the_field(self):
        """On the magnetic equator, going out, density only falls, with no step: less than a factor 1.5 in a hundredth of the radius."""
        r = np.arange(1.3, 5.5, .01); o = self.at(np.stack([r, 0 * r, 0 * r], 1)); d = np.diff(np.log(np.maximum(o[:, 0], 1e-20))); self.assertLessEqual(d.max(), 1e-5); self.assertGreater(d.min(), -np.log(1.5)); self.assertGreater(o[0, 0], 1e4 * o[-1, 0])

    def test_heat_leaks_outward(self): r = np.arange(1.3, 5., .05); o = self.at(np.stack([r, 0 * r, 0 * r], 1)); self.assertTrue((np.diff(o[:, 1]) <= 1.).all()); self.assertAlmostEqual(o[0, 1] / self.s.N.fT, 1, delta=.15)

    def test_feet_are_hotter_at_the_skin(self):
        """At the depth where 20 keV light leaves (optical depth two thirds across the lines), the foot of a line is hotter than its top: the field there lets light out from deeper."""
        def skin(mu):
            L = np.linspace(1.2, 6, 4000); r = L * (1 - mu * mu); ok = r > 1.001; L, r = L[ok], r[ok]; x = np.stack([r * np.sqrt(1 - mu * mu), 0 * r, r * mu], 1); o = self.at(x); ec = 11.6 * 500 * .5 * np.sqrt(1 + 3 * mu * mu) / r**3; k = .0004 + np.minimum((22 / ec)**2, 1); dn = np.gradient(L) * (1 - mu * mu)**1.5 / np.sqrt(1 + 3 * mu * mu); tau = np.cumsum((o[:, 0] * k * dn)[::-1])[::-1]; return o[np.argmin(np.abs(tau - 2 / 3)), 1]
        self.assertGreater(skin(.62), 1.4 * skin(0.))

    def test_volume_stands_for_the_noise(self):
        N = self.N; c = Camera(N.polar(9.5, 72, 100), (0, 0, .15), 62, 160, 90); s = N.fire(); a = s.render(c, N.HARD, 0., 2, stars=False); N.S3.bake_load(512, 256, 24); b = s.render(c, N.HARD, 0., 2, stars=False); N.S3.bake_load(0, 0, 0); self.assertLess(np.abs(a - b).sum() / a.sum(), .06); self.assertAlmostEqual(a.sum() / b.sum(), 1, delta=.02)


class WebT(unittest.TestCase):
    @classmethod
    def setUpClass(cls): import web; cls.B = web; cls.p = web.crab_points()

    def test_merging_keeps_light_and_dust(self):
        for k in (2, 8): q = self.B.merged(self.p, k); np.testing.assert_allclose(q[:, 4:].sum(0, dtype=float), self.p[:, 4:].sum(0, dtype=float), rtol=1e-4); self.assertLess(len(q), 1.15 * len(self.p) / k)

    def test_splitting_keeps_light_roughly_and_does_not_pop(self):
        """Move the camera a little: the light of the split points changes by no more than the move itself explains, and no point appears at full strength."""
        B = self.B; t = []
        for d in (0., .0005): c = Camera(B.VIEW * (.68 - d), fov=55, w=320, h=180); t.append(B.split(self.p.copy(), c)[:, 4:7].sum(dtype=float))
        self.assertAlmostEqual(t[0] / self.p[:, 4:7].sum(dtype=float), 1, delta=.12); self.assertAlmostEqual(t[1] / t[0], 1, delta=2e-3)

    def test_shared_slices(self):
        """A point keeps its light when it is shared between two slices."""
        B = self.B; c = Camera((0, 0, 5.), fov=20, w=64, h=64, up=(0, 1, 0)); G = B.glow_of(fill=0., torus=0., skin=0.); q = np.zeros((1, 8), np.float32); q[0, 3:7] = .05, 1, 1, 1; t = []
        for z in np.linspace(-.9, .9, 13): q[0, 2] = z; t.append(B.draw(c, G, q, 9)[..., 0].sum() * (5 - z)**2)
        np.testing.assert_allclose(np.array(t) / t[0], 1, rtol=.02)


class ShellT(unittest.TestCase):
    @classmethod
    def setUpClass(cls): import web; cls.B = web; cls.p = web.nova_points()

    def test_belt_and_caps(self):
        """Per unit of surface: the belt beats the land between by three or more, the caps by a fifth or more."""
        x = self.p[:, :3].astype(float); m = np.abs(LK.unit(x) @ self.B.NOVA_AX); l = self.p[:, 4:7] @ S.D.LUM; f = lambda a, b: l[(m >= a) & (m < b)].sum() / (b - a); mid = f(.15, .45); self.assertGreater(f(0, .05), 3 * mid); self.assertGreater(f(.88, 1.), 1.2 * mid)

    def test_light_is_spread_over_many_sizes(self): w = self.p[:, 3]; a, b = np.quantile(w, [.02, .999]); self.assertGreater(b / a, 8)


if __name__ == '__main__': unittest.main()
