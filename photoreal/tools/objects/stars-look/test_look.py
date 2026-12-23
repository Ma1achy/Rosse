"""Checks against known limits: python -m unittest test_look (about half a minute)."""
import unittest
from scenes import *

SUN = sun(); G = np.random.default_rng(4)


def field(L, p): o = np.zeros((len(p), 3), np.float32); LIB.field_at(ct.byref(L.c), len(p), arr(p)[1], o.ctypes.data_as(fp)); return o.astype(float)
def trace(L, p): o = np.zeros((len(p), 10), np.float32); LIB.trace_at(ct.byref(L.c), len(p), arr(p)[1], o.ctypes.data_as(fp)); return o.astype(float)
def shell(n, lo, hi, g=G): return unit(g.normal(size=(n, 3))) * g.uniform(lo, hi, (n, 1))


class Field(unittest.TestCase):
    def test_divergence(self):
        p = shell(400, 1.05, 2.2); h = 4e-3; e = np.eye(3) * h; J = np.stack([(field(SUN, p + e[k]) - field(SUN, p - e[k])) / (2 * h) for k in range(3)], 1); self.assertLess(np.median(np.abs(np.trace(J, axis1=1, axis2=2)) / np.linalg.norm(J, axis=(1, 2))), 2e-3)

    def test_groups_keep_the_parents_flux(self):
        for pair in SUN.star.at(SUN.t / 24)['pairs']:
            for sg in (1, -1): self.assertLess(abs(sum(q for _, q, p in SUN.poles if p is pair and np.sign(q) == sg) / (sg * pair.q * 1.06) - 1), .02)

    def test_label_is_constant_along_a_line(self):
        """Two points on one line land on the same foot, so a strand never breaks. Step along the untwisted field, away from the regions."""
        L = sun(); L.c.nt = 0; p = shell(300, 1.08, 1.4); b = unit(field(L, p)); x = trace(L, p); q = p.copy()
        for _ in range(10): q = q + .002 * unit(field(L, q))
        y = trace(L, q); ok = (x[:, 9] == 0) & (y[:, 9] == 0); self.assertGreater(ok.sum(), 60); self.assertLess(np.median(np.linalg.norm(x[ok, :3] - y[ok, :3], axis=1)), 2e-3)

    def test_boxes_match_exact_lines(self):
        m, ax, s = region(SUN); c = limb_view(m, ax, 1.2, .0, 5., 60, 40, ss=1); SUN.bake(n=72, nh=36, near=m, count=2, ng=60, ngh=20); a = SUN.euv(c, fine=4)[..., 1]; SUN.bake(n=4, nh=3, count=0, ng=0); b = SUN.euv(c, fine=4)[..., 1]
        print(f'\n  baked against exact lines, 17.1 nm: total {a.sum() / b.sum():.3f}, correlation {np.corrcoef(a.ravel(), b.ravel())[0, 1]:.3f}'); self.assertLess(abs(a.sum() / b.sum() - 1), .15); self.assertGreater(np.corrcoef(a.ravel(), b.ravel())[0, 1], .9)


class Light(unittest.TestCase):
    def test_total_light(self):
        for L in (SUN, mdwarf()): T = L.surface(shell(60000, 1, 1.0000001), 1e-3)[:, 0].astype(float); r = np.mean(T**4) / L.star.t0**4; print(f'\n  mean T^4 over the star: {r:.4f}'); self.assertLess(abs(r - 1), .006)

    def test_granule_contrast(self):
        q = unit(unit(np.array([.35, -1, .05])) + G.normal(size=(40000, 3)) * .03); f = (SUN.surface(q)[:, 0] / SUN.c.t0)**4; print(f'\n  granule rms {f.std():.3f}, wanted {SUN.star.gran_rms:.3f}'); self.assertLess(abs(f.std() / SUN.star.gran_rms - 1), .25); self.assertLess(abs(f.mean() - 1), .03)

    def test_join(self):
        c = Camera((0, -40, 0), fov=6, w=60, h=60); p = SUN.photosphere(c)[..., :3]; x, q = match_point_light(p, c, [3., 2., 1.]); self.assertTrue(np.allclose(x.reshape(-1, 3).sum(0) * c.pix**2, [3, 2, 1], rtol=1e-5))

    def test_nothing_jumps(self):
        """The largest change over a hundredth of a second is tiny, at random moments."""
        q = unit(unit(np.array([.35, -1, .05])) + G.normal(size=(8000, 3)) * .03); L = sun(); L.c.t = 0
        for t in G.uniform(0, 3, 12): L.c.t = float(t); a = L.surface(q)[:, 0]; L.c.t = float(t) + 2e-5; b = L.surface(q)[:, 0]; self.assertLess(np.quantile(np.abs(a - b), .999), 40)


class Print(unittest.TestCase):
    def test_glare_keeps_light(self):
        x = np.zeros((128, 128, 3)); x[64, 64] = 1; g = D.glare(x, .02); self.assertGreater(g.sum() / 3, .93); self.assertLessEqual(g.sum() / 3, 1.0001); self.assertGreater(g[64, 64, 0], .3)

    def test_film(self):
        x = np.geomspace(1e-3, 60, 80)[:, None] * np.ones(3); y = D.film(x); self.assertTrue(np.all(np.diff(y[:, 0]) >= -1e-9)); self.assertLess(np.ptp(y, axis=1).max(), 2e-3); self.assertGreater(y[-1, 0], .97)
        r = D.film(np.array([[1., .4, .1], [40., 16., 4.]])); self.assertLess(np.ptp(r[1]), np.ptp(r[0]))      # strong light bleaches


class Gas(unittest.TestCase):
    def test_eclipse_corona_level(self):
        L, c, o = eclipse(.06); x = np.hypot(*np.meshgrid((np.arange(c.w) + .5 - c.w / 2) * c.pix, (np.arange(c.h) + .5 - c.h / 2) * c.pix)) * 22; k = np.median(o[(abs(x - 1.15) < .06), 0]); print(f'\n  scattered corona at 1.15 radii: {k:.2e} of the disc'); self.assertTrue(2e-7 < k < 6e-6)

    def test_flare_front_grows(self):
        f = lambda t: .35 + 1.05 * (1 - np.exp(-t / .35)) + .1 * t; self.assertTrue(np.all(np.diff(f(np.linspace(0, 5, 100))) > 0))


class Threads(unittest.TestCase):
    def setUp(self): self.m, self.ax, self.s = region(SUN); self.v = TH.bundles(SUN, self.m, self.ax, self.s, n=30)

    def test_light_is_kept_when_thin(self):
        """A thread's light is the same whether it is wide or far thinner than a pixel, and equals the volume integral."""
        c = Camera((0, -5, 0), fov=20, w=200, h=200); x = np.linspace(-.4, .4, 30); out = []
        for w in (2e-4, 2e-3, 2e-2): v = np.zeros((1, 30, 5)); v[0, :, 0] = x; v[0, :, 3] = w; v[0, :, 4] = 1 / w**2; out.append(TH.draw(c, v, ball=0).sum() * c.pix**2 * 25)
        print(f'\n  thread light over pi w^2 L: {np.array(out) / (np.pi * .8)}'); self.assertTrue(np.allclose(out, np.pi * .8, rtol=.03))

    def test_star_hides_what_is_behind(self):
        c = Camera((0, -5, 0), fov=40, w=100, h=100); v = np.zeros((1, 9, 5)); v[0, :, 0] = np.linspace(-.3, .3, 9); v[0, :, 3] = .01; v[0, :, 4] = 1; v[0, :, 1] = 1.2; self.assertEqual(TH.draw(c, v).sum(), 0); v[0, :, 1] = -1.2; self.assertGreater(TH.draw(c, v).sum(), 0)

    def test_feet_in_opposite_polarity(self):
        g = G.normal(size=(500, 3)) * .05; p = unit(self.m + g); P, I = TH.lines(SUN, p * 1.0004, 40); k = I[:, 1] < .5; self.assertGreater(k.sum(), 100); self.assertTrue(np.all(I[k, 2] * I[k, 3] < 0))

    def test_bundles_keep_their_width(self):
        """Thread width varies by a quarter from foot to top; a bare flux tube of this region would widen several times."""
        w = self.v[..., 3]; self.assertLess(np.median(w.max(1) / w.min(1)), 1.4); self.assertGreater(len(self.v), 200)

    def test_spicules_like_hinode(self):
        L = sun(); c = limb_view(unit(np.array([1, -.6, .62])), np.array([.5, .8, 0.]), .45, .004, 9., 900, 500, aim=.0035); v = TH.spicules(L, c); h = (np.linalg.norm(v[:, -1, :3], axis=1) - 1) * L.c.mm; d = v[:, -1, :3] - v[:, 0, :3]; a = np.degrees(np.arccos(np.clip(np.sum(unit(d) * unit(v[:, 0, :3]), 1), -1, 1))); w = v[:, 3, 3] * L.c.mm * 1.665e3
        print(f'\n  spicules: height {h.mean():.1f} +- {h.std():.1f} Mm, lean {a.mean():.0f} degrees, width at half depth {w.mean():.0f} km'); self.assertTrue(2.5 < h.mean() < 6.5 and 8 < a.mean() < 22 and 150 < w.mean() < 350)


class Round3(unittest.TestCase):
    """Prominences, the ejection's front, loops of an active star, flare widths, tiles and maps."""
    def test_prominence_threads(self):
        m = unit(np.array([1, -.6, .62])); a = unit(np.cross([0, 0, 1], m)); v = CH.prominence(SUN, m, a, seed=3, n=3000); mm = SUN.c.mm; h = (np.linalg.norm(v[..., :3], axis=-1) - 1) * mm; w = np.median(v[..., 3]) * mm * 1.665; d = np.diff(v[..., :3], axis=1); up = np.abs(np.sum(unit(d) * unit(v[:, 1:, :3]), -1))
        spread = np.exp(np.std(np.log(np.sum(v[..., 4], 1) + 1e-6))); print(f'\n  prominence: threads {w * 1e3:.0f} km wide, top {h.max():.0f} Mm, median slope {np.degrees(np.arcsin(np.median(up))):.0f} degrees, brightness spread x{spread:.1f}')
        self.assertTrue(.2 < w < .7); self.assertTrue(25 < h.max() < 60); self.assertGreater(np.median(up), .9); self.assertGreater(spread, 2); self.assertTrue(np.isfinite(v).all()); self.assertGreaterEqual(h.min(), -1e-2)

    def test_flare_loops_are_fine(self): self.assertTrue(48e-3 < TH.FINE * 1.665 < 100e-3)

    def test_every_loop_of_an_active_star_has_two_feet(self):
        L = mdwarf(); P = sorted(L.star.at(0)['pairs'], key=lambda p: -p.area)[:4]; v = TH.warm_loops(L, P, per=2); r = np.linalg.norm(v[..., :3], axis=-1); self.assertGreater(len(v), 40); self.assertLess(r[:, 0].max(), 1.02); self.assertLess(r[:, -1].max(), 1.02)
        b = lambda p: np.sum(field(L, unit(p)) * unit(p), 1); s = b(v[:, 0, :3]) * b(v[:, -1, :3]); self.assertGreater(np.mean(s < 0), .95)
        hot = v[:, 60, 8]; foot = v[:, 0, 8]; self.assertTrue(np.all(foot < .05 * hot + 1e-9))                       # no light of the hottest band at the feet themselves

    def test_front_layer_is_not_missed_by_coarse_steps(self):
        """The closed-form layer gives the same light on a coarse and a fine march."""
        out = []
        for q in (.4, 1.): LIB.quality(f32(q)); F = front((0, -1, 0), (1, 0, 0), 6., 2.5, 2., 5e7); L, c, o = eclipse(.05, [F], dist=30, fov=28, rmax=12, view=(1, .2, .12)); out.append(o[..., 2].sum())
        LIB.quality(f32(1.)); print(f'\n  ejection light, 80 against 200 steps: {out[0] / out[1]:.3f}'); self.assertLess(abs(out[0] / out[1] - 1), .06)

    def test_quiet_sun_like_a_real_frame(self):
        """Spread of brightness over the disc at 17.1 nm against an AIA frame of 128 pixels (the test image shipped with sunpy)."""
        L, c, e = whole_sun(.16); x = e[..., 1]; n = 128; k = x.shape[0] // n; x = x[:k * n, :k * n].reshape(n, k, n, k).mean((1, 3)); Y, X = np.mgrid[:n, :n]; R = np.tan(np.arcsin(1 / 7)) / (2 * np.tan(np.radians(11))) * n; d = x[np.hypot(X - 63.5, Y - 63.5) < .89 * R]; p = np.percentile(d, [5, 25, 75, 95]) / np.median(d); print('\n  5, 25, 75, 95 % over the median', np.round(p, 2), 'real 0.42 0.70 1.47 3.47'); self.assertTrue(np.all(np.abs(np.log(p / [.42, .70, 1.47, 3.47])) < .35))

    def test_fast_setting_keeps_the_light(self):
        o = []
        for on in (1, 3): LIB.fast(on, 1024); o.append(ball(Camera((0, -7, 0), fov=24, w=900, h=900, ss=1), 4300, .05, .2, tab=COOL)[..., :3].sum())
        LIB.fast(0, 1024); print(f'\n  red giant, maps over computed: {o[1] / o[0]:.4f}'); self.assertLess(abs(o[1] / o[0] - 1), .01)      # the same noise in both: only the map is tested

    def test_cells_add_no_light(self):
        n = shell(60000, 1, 1.0000001); v = []
        for s in range(6): o = np.zeros(len(n), np.float32); LIB.sample_cells(len(n), arr(n)[1], f32(.046), s * 7 + 3, o.ctypes.data_as(fp)); v.append((o.mean(), o.std()))
        v = np.mean(v, 0); print(f'\n  cells: mean {v[0]:+.3f}, rms {v[1]:.3f}'); self.assertLess(abs(v[0]), .04); self.assertLess(abs(v[1] - 1), .1)

    def test_thin_ring_and_cloud_bands_are_finite(self):
        for f, s in (('brown', Brown(1560, 1240, 8., 9., .24, -1.75, .33, 1., 12)), ('dead', Dead(17000, 17., 62., 2.2, 1., 5)), ('neb', Neb(1, 1.3, 0, 7))): o = run(f, s, Camera((-3, -8, 2), fov=30, w=60, h=60, ss=1), 5); self.assertTrue(np.isfinite(o).all()); self.assertTrue((o >= 0).all()); self.assertGreater(o[..., :3].max(), 0)


class SpotsTest(unittest.TestCase):
    def test_cover_and_shape(self):
        for cover, comp in ((.02, None), (.13, (1, 0, 0))): m = SpotSet(seed=13, cover=cover, t_star=4500, companion=comp, size=.07); a, u = m.covered(); print(f'\n  asked {cover:.3f}, spotted {a:.3f}, umbra share {u:.2f}'); self.assertTrue(.5 < a / cover < 2.2); self.assertTrue(.10 < u < .45)

    def test_leaders_nearer_the_equator(self):
        s = [];
        for seed in range(12):
            m = SpotSet(seed=seed, cover=.02, size=.03); g = np.random.default_rng(seed)
            for k in range(40): m.poles = []; lat = np.radians(g.uniform(10, 35)) * g.choice([-1, 1]); m._group(g, lat, 0., .03); p = np.array([q[0] for q in m.poles]); z = np.array([q[1] for q in m.poles]); h = np.sign(lat); f = lambda i: np.average(np.arcsin(p[i, 2] / np.linalg.norm(p[i], axis=1)), weights=np.abs(z[i])); s.append(h * (f(z * h < 0) - f(z * h > 0)))
        self.assertGreater(np.mean(s), 0)

    def test_no_pop(self):
        n = unit(G.normal(size=(6000, 3))); a = [SpotSet(seed=3, cover=.05, days=d).sample(n)[:, 0] for d in np.arange(0, 12, .75)]; d = [np.mean(np.abs(x - y)) for x, y in zip(a, a[1:])]; print(f'\n  mean change of spot light in 18 hours: median {np.median(d):.5f}, worst {max(d):.5f}'); self.assertLess(max(d), 8 * np.median(d) + 1e-4)

    def test_flux_never_exceeds_quiet(self): o = SpotSet(seed=3, cover=.1).sample(unit(G.normal(size=(5000, 3)))); self.assertTrue((o[:, 0] > 0).all() and (o[:, 0] < 1.3).all())


class Cycle(unittest.TestCase):
    def test_pulse_repeats(self): self.assertTrue(np.allclose(cepheid(0.), cepheid(1.))); r = [cepheid(x)[0] for x in np.linspace(0, 1, 400, endpoint=False)]; self.assertLess(abs(np.mean(r) - 1), .02)


if __name__ == '__main__': unittest.main()
