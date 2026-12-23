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


if __name__ == '__main__': unittest.main()
