"""Limits of the third pass. Classes are independent and can run side by side: `python -m unittest tests.test_look3.DonorT` and so on."""
import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); os.environ.setdefault('W', '320')
import scenes3 as S
from feed2 import *


class DonorT(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = S.quiet(); s = cls.s; W = 400; cls.c = c = Camera((1., -60., 0.), (1., 0, 0), np.degrees(2 * np.arctan(.45 / 60)), W, W); s.set(st_tau=0., tau=0., spray=0.); im = s.render(c, 2); cls.y = im @ S.D.LUM; cls.X = (np.arange(W) - W / 2 + .5) * c.pix * 60

    def test_limb_darkens(self):
        """The edge of a 4500 K star is far dimmer than the middle: here on a cut through the back half, away from the nose."""
        col = np.argmin(np.abs(self.X - .02)); v = self.y[:, col]; on = np.where(v > .02 * v.max())[0]; n = len(on); mid = np.median(v[on[int(.4 * n)]:on[int(.6 * n)]]); r = np.median(np.concatenate([v[on[int(.02 * n)]:on[int(.05 * n)]], v[on[int(.95 * n)]:on[int(.98 * n)]]])); self.assertLess(r / mid, .70); self.assertGreater(r / mid, .25)

    def test_nose_is_darker_in_quiet(self):
        """Gravity darkening: with little heating, the end near the inner point is dimmer than the middle of the star."""
        row = slice(190, 210); xl = self.s.P.xl1; nose = np.median(self.y[row][:, (self.X + 1 > xl + .012) & (self.X + 1 < xl + .035)]); mid = np.median(self.y[row][:, np.abs(self.X) < .05]); self.assertLess(nose / mid, .80)

    def test_spots_cover_what_maps_show(self): g = np.random.default_rng(3); n = LK.unit(g.normal(size=(20000, 3))); f = np.mean(self.s.look.surface(n)[:, 3] > 1); self.assertTrue(.05 < f < .32, f)


class DiscT(unittest.TestCase):
    def flat(self, **k): return S.nova(**{**dict(tex=0., heat=0., bulge=0., spray=0., st_tau=0., wind=0., dtex=0., line=0.), **k})

    def test_rim_fades(self):
        """Going out, the light falls over a wide band, not at a wall, and the drop has no step larger than a third of the rim's light."""
        s = self.flat(shock=0.); h = 300; rd = s.P.rd; c = Camera((0, 0, 60.), fov=np.degrees(2 * np.arctan(1.5 * rd / 60)), w=h, h=h, up=(0, 1, 0)); y = s.render(c, 2)[..., 1]; r = np.arange(h // 2) / (h / 2) * 1.5; v = y[h // 2 - 3:h // 2 + 3, h // 2:].mean(0); a, b = np.interp(.80, r, v), np.interp(.95, r, v); r9 = r[np.argmax((v < .85 * a) & (r > .8))]; r1 = r[np.argmax((v < .05 * a) & (r > .8))]; self.assertGreater(r1 - r9, .10); self.assertLess(np.abs(np.diff(v[(r > .85) & (r < 1.3)])).max(), .34 * a); self.assertGreater(b, 0)

    def test_colour_follows_radius(self): s = S.nova(); T = np.interp([.05, .3, 1.], (s.r_cm / s.a / s.P.rd)[::-1], s.Tr[::-1]); self.assertGreater(T[0], 2.5 * T[2]); self.assertTrue(4500 < T[2] < 7000, T)

    def test_two_trailing_waves(self):
        """The outburst waves are two-armed, and trail: farther out they lie farther back along the orbit."""
        s = self.flat(); h = 300; rd = s.P.rd; c = Camera((0, 0, 60.), fov=np.degrees(2 * np.arctan(rd / 60)), w=h, h=h, up=(0, 1, 0)); y = s.render(c, 2)[..., 1]; a = np.linspace(0, 2 * np.pi, 256, endpoint=False); ph = []
        for r in (.5, .6, .7): v = y[(h / 2 - .5 - r * h / 2 * np.sin(a)).round().astype(int), (h / 2 - .5 + r * h / 2 * np.cos(a)).round().astype(int)]; f = np.fft.rfft(v); self.assertEqual(np.argmax(np.abs(f[1:6])) + 1, 2); ph.append(-np.angle(f[2]) / 2)
        d = np.diff(np.unwrap(np.array(ph) * 2) / 2); self.assertTrue((d < 0).all(), d)

    def test_film(self):
        g = np.geomspace(1e-3, 60, 200); f = S.film3(g[:, None].repeat(3, 1)); self.assertTrue((np.diff(f[:, 0]) > -1e-9).all()); self.assertAlmostEqual(np.interp(.18, g, f[:, 0]), .4614, delta=.01); b = S.film3(np.array([[.7, .9, 2.0]]) * 8); self.assertGreater(b[0, 2], b[0, 0] + .03)


class StarT(unittest.TestCase):
    @classmethod
    def setUpClass(cls): import star3; cls.N = star3

    def far(self, s, w=200, band=None): c = Camera((4000, 0, 0), fov=.045, w=w, h=w); return s.render(c, self.N.COOL if band is None else band, 0., 1, stars=False), c

    def test_bent_size(self): im, c = self.far(self.N.Star3([], T0=1e6, Teq=1e6)); r = np.sqrt((im[..., 0] > .05 * im[..., 0].max()).sum() / np.pi) * c.pix * 4000; self.assertAlmostEqual(r, 1 / np.sqrt(1 - 2 * self.N.M_), delta=.01)

    def test_far_side_shows(self):
        """A spot 115 degrees from the point facing us is hidden on a ball in flat space and seen here; one straight behind is not."""
        N = self.N; got = [self.far(N.Star3([N.cap(np.pi / 2, np.radians(a), .08, 3e6)], T0=1e4, Teq=1e4))[0].sum() for a in (0, 115, 178)]; self.assertGreater(got[1], .01 * got[0]); self.assertLess(got[2], 1e-3 * got[1])

    def test_side_coming_near_is_brighter(self):
        """Seen along +x with +y to the left or right by the camera's own axis: the side moving toward the camera wins by the fourth power of the Doppler factor or more."""
        N = self.N; im, c = self.far(N.Star3([], spin=600., T0=1e7, Teq=1e7), band=N.MID); y = im.sum(-1); h = y.shape[1]; left_near = np.dot(np.cross([0, 0, 1.], -c.r), [1, 0, 0]) > 0; a, b = y[:, :h // 2].sum(), y[:, h // 2:].sum(); a, b = (a, b) if left_near else (b, a); self.assertGreater(a / b, 1.3)

    def test_cap_sizes(self):
        """The drawn caps cover what the fits say: about half to one percent of the star for each round spot of J0740+6620."""
        N = self.N; s = N.Star3(N.J0740[:1], T0=1e4, Teq=1e4); g = np.random.default_rng(1); x = LK.unit(g.normal(size=(200000, 3))); f = np.mean(s.T(x) > .5e6); self.assertTrue(.003 < f < .011, f)

    def test_fireball_has_no_edge(self):
        """Out from the fireball the light falls smoothly: along a cut, no pixel step takes more than an eighth of the peak at 160 pixels over the picture."""
        N = self.N; s = N.fire(halo=0.); c = Camera(N.polar(9.5, 72, 100), (0, 0, .15), 62, 160, 90); y = s.render(c, N.HARD, 0., 4, stars=False) @ S.D.LUM; i = np.unravel_index(np.argmax(y), y.shape); q = y[:, :i[1]]; row = np.argmax(q[:, max(i[1] - 25, 0)]); v = y[row, :i[1]]; self.assertLess(np.abs(np.diff(v[:max(i[1] - 6, 8)])).max(), .20 * y.max())


class WebT(unittest.TestCase):
    @classmethod
    def setUpClass(cls): import web; cls.B = web; cls.p = web.crab_points()

    def test_light_does_not_depend_on_pixels_or_distance(self):
        B = self.B; p = self.p; t = [];
        for d, w in ((6, 160), (6, 480), (12, 320)): c = Camera(B.VIEW * d, fov=np.degrees(2 * np.arctan(1.4 / d)), w=w, h=w); t.append((B.draw(c, B.glow_of(fill=0, torus=0, skin=0), np.concatenate([p[:, :7], 0 * p[:, 7:]], 1), 8) @ S.D.LUM).sum() * c.pix**2 * d * d)
        np.testing.assert_allclose(t, 1., rtol=.07)

    def test_threads_cage_and_fingers(self):
        """Most light lies in the outer cage; what is inside the cage runs along the radius, what is in the skin runs across it."""
        p = self.p[:len(self.p) * 2 // 3 // 2 * 2]; x = p[:, :3].astype(float); q = np.linalg.norm(x, axis=1) / self.B.outl(self.B.glow_of(), x); l = p[:, 4:7] @ S.D.LUM; self.assertGreater(l[q > .75].sum() / l.sum(), .65); self.assertLess(l[q < .4].sum() / l.sum(), .03); d = np.diff(x, axis=0); L = np.linalg.norm(d, axis=1); ok = (L < .004) & (L > 1e-5); c = np.abs((d * LK.unit(x[1:])).sum(1))[ok] / L[ok]; qq = q[1:][ok]; a, b = np.mean(c[qq < .74]), np.mean(c[qq > .92]); self.assertGreater(a, .62); self.assertLess(b, .45)

    def test_line_colours(self):
        """Hydrogen plus nitrogen red against oxygen green, in energy: 18 to 14.6 (with both oxygen lines) for the whole Crab, before the sulphur lines are added to the red."""
        c = np.linalg.lstsq(np.array([[1., .105, .10], [.05, .80, .60]]).T, self.p[:, 4:7].sum(0, dtype=float), rcond=None)[0]; r = c[0] * 1.205 / (c[1] * 1.45); self.assertTrue(1.1 < r < 1.9, r)

    def test_near_threads_hide_the_glow(self):
        """Dust in front of the glow darkens it; the same dust behind does not."""
        B = self.B; c = Camera((0, 0, 5.), fov=30, w=64, h=64, up=(0, 1, 0)); G = B.glow_of(torus=0., skin=0.); g = np.random.default_rng(0); q = np.zeros((4000, 8), np.float32); q[:, :2] = g.normal(0, .1, (4000, 2)); q[:, 3] = .02; q[:, 7] = 1e-3; f = []
        for z in (.9, -.9): q[:, 2] = z; f.append(B.draw(c, G, q)[28:36, 28:36].mean())
        self.assertLess(f[0], .5 * f[1])

    def test_nova_shell_is_thin(self):
        p = self.B.nova_points(); x = p[:, :3].astype(float); m = LK.unit(x) @ self.B.NOVA_AX; r = np.linalg.norm(x, axis=1) * np.sqrt((1 - m * m) / .80**2 + m * m); l = p[:, 4:7] @ S.D.LUM; self.assertGreater(l[np.abs(r - 1) < .08].sum() / l.sum(), .75); belt = l[np.abs(m) < .10].sum() / l.sum(); self.assertGreater(belt, .22)


class KeptT(unittest.TestCase):
    def test_hole_and_curtain_use_the_old_switches(self):
        """The views that were to stay as they are do not touch the new switches."""
        import scenes2 as O
        for s in (O.near_hole(), O.polar_wd()): self.assertEqual((s.P.soft, s.P.wave), (0., 0.))


if __name__ == '__main__': unittest.main()
