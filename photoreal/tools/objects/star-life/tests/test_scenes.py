"""python tests/test_scenes.py: the tracer, the shells, the hunter, the arc and the quarry against known limits. About half a minute."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from shell import *
import hunter as HU
ONE = dict(up=(1, 1, 1), low=(1, 1, 1))
def ball(m, W, **k): scene([put((0, 0, 0), 1, None, k.pop('kind'), m)]); c = Cam((0, -6, 0), (0, 0, 0), 30, 48, 48); return draw(c, W, 96, k.pop('depth', 24))
class T(unittest.TestCase):
    def setUp(self): reset(); glow([]); v, t = ico(4); self.k = mesh(v, t)
    def test_white_skin_vanishes_in_even_light(self): a = ball(mat(SKIN, R0=.04, rough=.5, vary=0, alb=(1, 1, 1)), world(**ONE), kind=self.k); on = a[..., 3] == 1; self.assertAlmostEqual(a[on][:, 0].mean(), 1, delta=.03)
    def test_clear_flesh_vanishes_in_even_light(self): a = ball(mat(FLESH, ior=1.36), world(**ONE), kind=self.k, depth=40); on = a[..., 3] == 1; self.assertAlmostEqual(a[on][:, 0].mean(), 1, delta=.02)
    def test_shell_is_black(self): a = ball(mat(), world(**ONE), kind=self.k); on = a[..., 3] == 1; r = a[on][:, 0].mean(); self.assertTrue(.03 < r < .12, r)
    def test_shell_disappears_among_its_own_heat(self): a = ball(mat(rough=.1, vary=0), world(**ONE, mode=1, heat=1.), kind=self.k); on = a[..., 3] == 1; self.assertAlmostEqual(a[on][:, 0].mean(), 1, delta=.03)
    def test_drive_line_from_one_face_only(self):
        k = mesh(*whole(record('astrophage'), 5)); m = mat(); c = Cam((0, -6, 0), (0, 0, 0), 30, 48, 48); o = []
        for d in ((0, -1, 0), (0, 1, 0)): scene([put((0, 0, 0), 1, face(d), k, m)]); o.append(draw(c, world(mode=2, heat=0., line=1.), 16, 4)[..., 0].sum())
        self.assertGreater(o[0], 50); self.assertLess(o[1], .01 * o[0])
    def test_records_stay_in_range_and_repeat(self):
        r = record('astrophage')
        for i in range(30):
            q = relative(r, i, 1.)
            for k in LO: self.assertTrue(LO[k] <= q[k] <= HI[k])
        a, b = whole(relative(r, 3), 4), whole(relative(r, 3), 4); self.assertTrue(np.array_equal(a[0], b[0])); self.assertEqual(lend(r, record('lantern'), 'face')['face'], record('lantern')['face'])
    def test_shells_stay_near_a_ball(self):
        for i in range(12): R = np.linalg.norm(whole(relative(record('astrophage'), i, 1.), 5)[0], axis=1); self.assertTrue(.75 < R.min() and R.max() < 1.3, (i, R.min(), R.max()))
    def test_crowd_does_not_overlap(self): from scenes_cell import crowd; b = np.array([x[:4] for x in crowd(np.random.default_rng(1), 300, ((-9, -9, -9), (9, 9, 9)), [0], 0)]); d = np.linalg.norm(b[:, None, :3] - b[None, :, :3], axis=-1) + 9 * np.eye(len(b)); self.assertGreater((d - b[:, None, 3] - b[None, :, 3]).min(), .1)
    def test_hunter_is_one_closed_skin(self):
        for n in HU.HUNT['hunters']: (p, t), _ = HU.body(HU.HUNT['hunters'][n], n=60); e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); _, c = np.unique(e, axis=0, return_counts=True); self.assertEqual(int((c % 2).sum()), 0); a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]; self.assertGreater(np.sum(a * np.cross(b, c)) / 6, 10)
    def test_quarry_column(self):
        import quarry as Q; p = Q.I.ball(6000); c = Q.column(p, (-.6, -.76, .02)); self.assertAlmostEqual(c.mean(), 1, delta=.05); self.assertGreaterEqual(c.min(), 0); w = [1., .5, .2]; last = 9.
        for tau in (0, .3, 1, 5, 50, 800): o = np.zeros((1, 3), np.float32); Q.Q.cloud_light(1, F([.8])[1], F([.7])[1], F([tau])[1], F(Q.CLEAN)[1], f32(4.), f32(0.), o.ctypes.data_as(fp)); self.assertLess(o[0, 1], last); last = o[0, 1]
        self.assertLess(last, .02)
    def test_arc(self):
        import arc as A; L = A.sun(); r = A.records(years=['bloom:0.3'])[0]; a = A.Arc(L, r, planet=-.5, n=300); rate, W = r['arc']['out'], r['arc']['powerOut']; V, wide, dens, face_, watt = a.sets[0]; end = np.linalg.norm(V[:, -1] - a.now, axis=1); self.assertLess(np.median(end), 4 * a.Rp); self.assertLess(np.abs(np.linalg.norm(V[:, 0], axis=1) - 1).max(), .06)
        ds = np.linalg.norm(np.diff(V, axis=1), axis=-1); tot = (np.pi * wide**2 * dens * watt)[:, 1:] * ds * a.R**3; self.assertAlmostEqual(tot.sum() / W, 1, delta=.35)             # lumps and the pause at the turn move it about
        mu = np.linspace(-1, 1, 4001); self.assertAlmostEqual(np.trapezoid(A.lobe(mu), mu) * 2 * np.pi, 1, places=4)
if __name__ == '__main__': unittest.main(verbosity=1)
