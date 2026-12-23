"""python -m unittest test_object_speed.LayerT (or BricksT, SheetT, SizesT, JoinT): software WebGPU, each class about half a minute. Uses only data/, so it runs on this branch alone;
the comparisons with the owners' renderers need inputs.py first (try_jet.py, conv.py, try_shell.py)."""
import json, os, unittest
import numpy as np
from run import run, HERE
import try_shell as S
Y = np.array([.2126, .7152, .0722]); d = json.load(open(HERE + '/data/disc.json')); DISC = dict(discs=['disc'], jet=False, shells=[])


def cam(**k): c = dict(d['cam']); c.update(w=400, h=225, pix=c['pix'] * 4); c.update(k); return c


class LayerT(unittest.TestCase):
    def test_step_time_and_edges(self):
        L = dict(kind='layer'); fine, one, late, late1 = run([dict(cam=cam(), objects=[L], set=dict(step=.15)), dict(cam=cam(), objects=[L]), dict(cam=cam(), objects=[L], t=1e7), dict(cam=cam(), objects=[L], t=1e7 + 1e-5)], DISC); f, o = fine['light'] @ Y, one['light'] @ Y
        self.assertAlmostEqual(o.sum() / f.sum(), 1, delta=.04); self.assertLess(one['reads'][one['reads'] > 0].mean(), 120)
        a, b = late['light'] @ Y, late1['light'] @ Y; self.assertAlmostEqual(a.sum() / f.sum(), 1, delta=.12); self.assertLess(np.abs(a - b).sum() / a.sum(), .05)      # any time works, and a short time later looks nearly the same
        self.assertTrue(np.isfinite(one['light']).all()); self.assertTrue((one['shows'] >= 0).all() and (one['shows'] <= 1).all()); self.assertLess(np.median(one['shows'][o > np.percentile(o[o > 0], 60)]), .01)     # opaque


class BricksT(unittest.TestCase):
    def test_against_the_sum_of_the_cells(self):
        """Nothing in front of anything: light on the picture is the light stored. Extinction off, from far away."""
        import try_jet as J; h = J.H; far = 20000.; c = dict(eye=[0, -far, 0], f=[0, 1, 0], r=[1, 0, 0], u=[0, 0, 1], pix=700 / 700 / far, w=700, h=160); a = run([dict(cam=c, objects=[dict(J.obj(), kappa=[0, 0, 0])], set=dict(step=s)) for s in (.5, 1.)], J.MK); want = np.array(h['total'][:3]) @ J.LINES + h['total'][3:6]
        for x in a: np.testing.assert_allclose(x['light'].sum((0, 1)), want, rtol=.05)
        self.assertLess(a[1]['reads'].mean(), .7 * a[0]['reads'].mean())


class SheetT(unittest.TestCase):
    def test_light_and_truth(self):
        c = S.cam(3.6, 480, 270, S.SH[0]['most']); a = run([dict(cam=c, objects=[S.obj(0)], set=dict(step=s)) for s in (.4, 1.)], dict(discs=[], jet=False, shells=['data/shell0.bin'])); f, o = [x['light'] @ Y for x in a]; self.assertAlmostEqual(o.sum() / f.sum(), 1, delta=.03)
        far = 400.; R = S.SH[0]['most']; f_ = -np.array(c['eye']); f_ /= np.linalg.norm(f_); q = dict(c, eye=(-f_ * far * R).tolist(), pix=1 / far / 60, w=140, h=140); z = run([dict(cam=q, objects=[S.obj(0)])], dict(discs=[], jet=False, shells=['data/shell0.bin']))[0]
        self.assertAlmostEqual((z['light'] @ Y).sum() * (R / 60)**2 / (np.sum(S.colours(S.SH[0]), 0) @ Y), 1, delta=.03)        # a shell gives its whole light however it is folded


class SizesT(unittest.TestCase):
    def test_same_light_at_every_size(self):
        import same_light as H
        for k, r in H.table((60, 24, 11, 6.5, 5, 4, 2)).items():
            for q in r: self.assertAlmostEqual(q[2], 1, delta=.09, msg='%s at %g pixels' % (k, q[0]))


class JoinT(unittest.TestCase):
    def test_one_event(self):
        """The rule of object-join.wgsl, in Python: cut anywhere, a ray through dust, an object and dust gives the same light."""
        def ray(cuts, at=.37, light=2., shows=.25, k=1.3, glow=.8):
            tr, out = 1., 0.
            for a, b in zip(cuts, cuts[1:]):
                for p, q, obj in ((a, min(max(at, a), b), False), (min(max(at, a), b), b, a <= at < b)):
                    if obj: out += tr * light; tr *= shows
                    e = np.exp(-k * (q - p)); out += tr * glow / k * (1 - e); tr *= e
            return out, tr
        np.testing.assert_allclose(ray([0, 1]), ray([0, .1, .37, .5, 1]), rtol=1e-12); np.testing.assert_allclose(ray([0, 1]), ray(np.linspace(0, 1, 77)), rtol=1e-12)


if __name__ == '__main__': unittest.main()
