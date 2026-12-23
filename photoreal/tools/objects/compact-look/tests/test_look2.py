"""Limits of the second pass. Classes are independent: run them side by side, e.g. `python -m unittest tests.test_look2.FlowT`."""
import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); os.environ.setdefault('W', '320')
import scenes2 as S
from feed2 import *


class FlowT(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.f = flow_maps(1); cls.m = (cls.f.maps.astype(float) - 112) / 28; cls.s = S.near_hole(star_age=3000.)

    def test_even_statistics(self): self.assertLess(abs(self.m.mean()), .08); np.testing.assert_allclose(self.m.std(axis=(0, 1, 2)), 1, atol=.12)

    def test_wakes_trail(self):
        """Following a feature outward must lead backward along the orbit."""
        a = self.m[..., 0]; c = [np.mean(a[:, 40:110] * np.roll(a, -k, 2)[:, 50:120]) for k in range(-120, 121)]; self.assertLess(np.argmax(c) - 120, -8)

    def test_loop_closes(self):
        """The step from the last frame to the first is no larger than any other step."""
        F, nu, n = self.f.shape; u = -.5 + (np.arange(nu) + .5) / nu; sh = np.exp(-1.5 * u) * self.f.span / F * n; j = np.arange(n); r = []
        for k in range(F): nxt = self.m[(k + 1) % F]; r.append(np.sqrt(np.mean([(np.interp((j + sh[i]) % n, j, nxt[i, :, 1]) - self.m[k, i, :, 1])**2 for i in range(20, nu - 20, 10)])))
        self.assertLess(r[-1], 1.35 * np.median(r))

    def test_no_winding_and_no_fading(self):
        g = np.random.default_rng(1); lr, ph = g.uniform(-6, -.1, 40000), g.uniform(0, 6.28, 40000); sd, gr = [], []
        for t in (0., 9.1, 1e4, 1e6): a = self.s.eddies(lr, ph, t)[:, 0]; b = self.s.eddies(lr + .003, ph, t)[:, 0]; sd.append(a.std()); gr.append(np.abs(a - b).mean())
        self.assertLess(np.ptp(sd), .10); self.assertLess(max(gr) / min(gr), 1.12)

    def test_eddies_ride_with_the_gas(self):
        """Between two close times the pattern at each radius turns by the Kepler rate."""
        s = self.s; ph = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
        for lr in (-.4, -1.3, -3.1):
            om = s.P.gm * (s.P.rd * np.exp(lr))**-1.5; dt = .03 / om; a, b = (s.eddies(np.full(4096, lr), ph, 5 + t)[:, 0] for t in (0, dt)); c = np.fft.irfft(np.fft.rfft(b) * np.conj(np.fft.rfft(a))); k = np.argmax(c[:400]); self.assertAlmostEqual(ph[k] / .03, 1, delta=.12)


class DiscT(unittest.TestCase):
    def test_disc_light_follows_its_temperature_law(self):
        s = S.nova(tex=0., heat=0., shock=0., bulge=0., spray=0., st_tau=0., over=0., wind=0., dtex=0., line=0.); h = 180; rd = s.P.rd; c = Camera((0, 0, 60.), fov=np.degrees(2 * np.arctan(rd / 60)), w=h, h=h, up=(0, 1, 0)); im = s.render(c, 2)[..., 1]; y, x = np.mgrid[:h, :h]; r = np.hypot(x - h / 2 + .5, y - h / 2 + .5) / (h / 2); m = (r > .15) & (r < .6); T = np.interp(-r[m], -(s.r_cm / s.a / rd), s.Tr); self.assertAlmostEqual(im[m].sum() / sum(light(EYE, t)[1] for t in T), 1, delta=.25)

    def test_disc_luminosity(self): s = S.nova(); self.assertAlmostEqual(s.lum / (U.G * U.MSUN * .81 * 1.7e17 / (2 * s.r1)), 1, delta=.1)

    def test_turbulent_heat_keeps_the_mean(self):
        s = S.nova(); g = np.random.default_rng(0); e = s.eddies(g.uniform(-4, -.4, 40000), g.uniform(0, 6.3, 40000), 1.)[:, 1]; k = s.P.heat; self.assertAlmostEqual(np.mean((1 + k * np.clip(e, -2.2, 3.2))**4) / (1 + 6 * k * k), 1, delta=.12)


class HoleT(unittest.TestCase):
    def test_shadow_size(self):
        """With no gas the dark disc has impact radius sqrt(27) GM/c2 for a far camera."""
        s = S.near_hole(tau=0.); M = s.P.M; r = 1500.; c = Camera((-r * M, 0, 0), fov=np.degrees(2 * np.arctan(9 / r)), w=240, h=240); im = s.render(c, 1, S.sky(), 1.); y, x = np.mgrid[:240, :240]; R = np.hypot(x - 119.5, y - 119.5) * c.pix * r; dark = im[..., 1] == 0; got = np.sqrt(dark.sum() / np.pi) * c.pix * r; self.assertAlmostEqual(got / np.sqrt(27), 1, delta=.03)

    def test_approaching_side_is_brighter(self):
        S.SPP = 1; s, c, im, w, _ = S.hole_view('hole_near'); h = im[..., 1]; W = h.shape[1]; self.assertGreater(h[:, :W // 2].sum(), 2.5 * h[:, W // 2:].sum())


class FilmT(unittest.TestCase):
    def test_colours_are_printed_as_they_are(self):
        dec = lambda v: ((v + .055) / 1.055)**2.4; wb = np.array(light(EYE, 9500)); wb /= wb @ S.D.LUM
        for T in (4500, 5300, 30000):
            x = np.array(light(EYE, T)) / wb; x /= x @ S.D.LUM
            for lv in (.1, .3): b = dec(S.film2((x * lv)[None])[0]); self.assertAlmostEqual(b[0] / b[2] / (x[0] / x[2]), 1, delta=.09)

    def test_film_rises(self): g = np.geomspace(1e-3, 30, 100)[:, None].repeat(3, 1); f = S.film2(g); self.assertTrue((np.diff(f[:, 0]) >= -1e-9).all()); self.assertGreater(f[-1, 0], .98)


class DonorT(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.s = S.nova()

    def test_spot_cover(self):
        """Roche tomography: 18-25 % of a hemisphere. Penumbra included, a wide band is allowed."""
        g = np.random.default_rng(3); n = LK.unit(g.normal(size=(20000, 3))); q = self.s.look.surface(n)[:, 3]; f = np.mean(q > 1); self.assertTrue(.08 < f < .32, f)

    def test_shadow_band(self): k = self.s.share; i = k.shape[0] // 2; self.assertLess(k[i, 0], .1); self.assertGreater(k.max(), .9)

    def test_heat_is_below_what_arrives(self):
        s = self.s; self.assertLess(U.SIGMA * s.heat.max(), .5 * 2.3 * s.lum / (4 * np.pi * ((1 - .72) * s.a)**2) * 6)


class StarT(unittest.TestCase):
    @classmethod
    def setUpClass(cls): import star2; cls.N = star2

    def test_size_with_bending(self):
        N = self.N; c = Camera((4000, 0, 0), fov=.045, w=300, h=300); P = N.Pulsar(np.full((64, 128), 1e6, np.float32), ld=0.); im = P.render(c, EYE, 0., 1); r = np.sqrt((im[..., 1] > .3 * im.max()).sum() / np.pi) * c.pix * 4000; self.assertAlmostEqual(r, 1 / np.sqrt(1 - 2 * N.M_), delta=.01)

    def test_uniform_star_brightness(self):
        N = self.N; c = Camera((4000, 0, 0), fov=.045, w=60, h=60); im = N.Pulsar(np.full((64, 128), 1e6, np.float32), ld=0.).render(c, EYE, 0., 1); self.assertAlmostEqual(im[30, 30, 1] / light(EYE, 1e6 * np.sqrt(1 - 2 * N.M_))[1], 1, delta=.02)

    def test_lanes_are_cold_and_long(self):
        N = self.N; t = N.heat_map(nv=256); self.assertGreater(np.quantile(t, .97) / np.quantile(t, .03), 1.6); self.assertLess(t.max() / t.min(), 4.5)

    def test_glitch_heat_is_within_what_was_never_seen(self):
        """Vela's light changed by under 3 % after a large glitch (ROSAT)."""
        N = self.N; a, b = N.heat_map(nv=256, caps=N.CAPS), N.heat_map(nv=256, caps=N.CAPS, fault=N.FAULT); w = np.sin(np.pi * (np.arange(256) + .5) / 256)[:, None]; d = (b.astype(float)**4 * w).sum() / (a.astype(float)**4 * w).sum() - 1; self.assertTrue(0 < d < .03, d)

    def test_brightness_ledger(self):
        import brightness
        for k, (want, used) in brightness.ledger().items():
            if used: self.assertTrue(.6 < used / want < 1.6, k)


class NebulaT(unittest.TestCase):
    def test_threads_point_inward(self):
        """Direction measure: +1 all outward, -1 all round the skin. nebula-physics.md asks for more than +0.1. The grid must resolve the threads: with 128 cells across, the same nebula reads 0.0. Taken below the skin (its smallest radius is 0.8), which always runs round the rim."""
        import nebula as B; from scipy.ndimage import gaussian_filter; v = np.asarray(B.volume(1, 5.4, .082, n=256)[0])[..., 0]; n = v.shape[0]; z, y, x = (np.stack(np.meshgrid(*[(np.arange(n) + .5) / n * 2 - 1] * 3, indexing='ij'))) * 1.16; r = np.sqrt(x * x + y * y + z * z); g = np.gradient(gaussian_filter(v, 1.5)); gr = (g[0] * z + g[1] * y + g[2] * x) / r; m = (r > .54) & (r < .80); t = sum(q * q for q in g) - gr * gr; a, b = t[m].sum() / 2, (gr[m]**2).sum(); print('thread direction %.2f' % ((a - b) / (a + b))); self.assertGreater((a - b) / (a + b), .1)

    def test_total_light(self):
        import nebula as B; c = Camera(B.VIEW * 30, fov=5.4, w=100, h=100); im = B.march(c, 1) * B.neb_unit(); lum = 4 * np.pi * (im @ np.array([.2126, .7152, .0722])).sum() * (c.pix * 30 * B.R_NEB / 100)**2; self.assertAlmostEqual(lum / (B.L_NEB * 1e-7 * B.KCD), 1, delta=.15)


if __name__ == '__main__': unittest.main()
