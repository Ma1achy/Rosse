import path, unittest, numpy as np
import view, single, multi, maps


class T(unittest.TestCase):
    def test_strong_field(self):
        """The thin-lens answer tends to exact Schwarzschild rays: light error 2.2/r (r in GM/c^2), for any alignment."""
        for ro in (300, 1e4, 1e6):
            rs = 1e10; tE = np.sqrt(4 / ro * rs / (ro + rs))
            for u in (.1, 1., 3.): e = view.exact(u * tE, ro, rs); self.assertLess(abs((e[0][1] + e[1][1]) / single.amp(u) - 1), 2.4 / ro + 1e-6)

    def test_hand_over(self):
        """Point, two images and traced picture hold the same light; merging close images moves no pixel by over 1 per cent of the star's peak."""
        for u in (.2 + .1j, 1. + 0j, 2.5j):
            f = [view.spots(u, 1., k)[1].sum() for k in ('point', 'images')]; self.assertAlmostEqual(f[0], f[1], 12)
            p = [(q * a).sum() / a.sum() for q, a in (view.spots(u, 1., k) for k in ('point', 'images'))]; self.assertAlmostEqual(abs(p[0] - p[1]), 0, 12)
        worst = 0
        for u in (.05, .5, 1., 2.):
            for sep in np.linspace(.05, .35, 13):       # what is drawn (a blend) against two true images, Gaussian star of 0.8 px
                th = sep / np.sqrt(u * u + 4); w = view.share_images(sep)
                a, b = (view.splat(np.zeros((21, 21)), q + 10 + 10j, f, .8) for q, f in (view.spots(u + 0j, th, k) for k in ('point', 'images'))); worst = max(worst, (1 - w) * np.abs(a - b).max() / a.max())
        self.assertLess(worst, .01)

    def test_picture_keeps_light(self):
        z = np.array([0j]); e = np.array([1.]); R = np.array([.1]); F = np.array([[1., 2., 3.]]); Gm = np.array([[0., .4, .8]])
        for u in (.0, .15, .6):
            im = view.rays(400, 2.2, 4, z, e, np.array([u + 0j]), R, F, Gm).sum((0, 1))
            for b in range(3): self.assertLess(abs(im[b] / F[0, b] / single.disc_limb(max(u, 1e-9), .1, Gm[0, b]) - 1), 3e-3)


class M(unittest.TestCase):
    def test_mean_and_growth(self):
        """Mean of the map is the smooth lens; ripples fade as the source grows; single star gives the single-lens formula."""
        m, s, c = maps.magnification_map(.394, .395, .394, 8, 256, cell=.12); mu = 1 / ((1 - .394)**2 - .395**2); self.assertLess(abs(m.mean() / mu - 1), .04)
        r = [maps.smooth(m, k).std() for k in (1, 4, 16, 64)]; self.assertTrue(all(np.diff(r) < 0)); self.assertAlmostEqual(maps.smooth(m, 20).mean() / m.mean(), 1, 6)

    def test_one_star(self):
        """Interpolated shooting against the exact formula for a lone star."""
        import numpy as np
        hx = .1; x = np.linspace(-6, 6, 121); X, Y = np.meshgrid(x, x); sx = np.array([.013]); sy = np.array([-.021]); mm = np.array([1.]); ax, ay = maps._bend(X, Y, sx, sy, mm)
        h, l = maps._lists(sx, sy, mm, -6., -6., hx, hx, 120, 120, 3, hx); m, _ = maps._deposit(X - ax, Y - ay, 40, 2., 100, -6., -6., hx, hx, sx, sy, mm, h, l)
        g = (np.arange(100) + .5) * .04 - 2; U = np.hypot(*np.meshgrid(g - .013, g + .021)); k = (U > .3) & (U < 1.9); d = m[k] / single.amp(U[k]) - 1; self.assertLess(d.std(), .02); self.assertLess(abs(d.mean()), 2e-3)
