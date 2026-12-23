"""python -m unittest test_object_speed.LayerT (or BricksT, SheetT, SizesT, FewT, PathT, SmallT, JoinT): software WebGPU, each class about half a minute. Uses only data/, so it runs on this branch alone;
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


class FewT(unittest.TestCase):
    """Fewer rays."""
    def frames(self, n, **k): return [dict(cam=cam(w=240, h=136, pix=d['cam']['pix'] * 1600 / 240), t=i * k.get('dt', 0)) for i in range(n)]
    def test_still_view_becomes_the_full_picture(self):
        o = [dict(kind='layer')]; f = self.frames(33); a = run([dict(objects=o, frames=f[:1], keep=[0], block=[1, 1], few=dict(reuse=False))] + [dict(objects=o, frames=f, keep=[0, 32], block=b) for b in ([2, 2], [4, 2], [4, 4])], DISC); t = a[0]['pic'][0]
        for z in a[1:]: np.testing.assert_allclose(z['pic'][1], t, atol=2e-3 * t.max()); self.assertAlmostEqual(z['pic'][0][..., :3].sum() / t[..., :3].sum(), 1, delta=.06)      # and the very first frame has the right light
    def test_moving_gas_is_followed(self):
        dt = 2 * np.pi / (d['P']['gm'] * d['P']['rd']**-1.5) / 300; o = [dict(kind='layer')]; f = self.frames(12, dt=dt); full, few, stuck = run([dict(objects=o, frames=f[11:], keep=[0], block=[1, 1], few=dict(reuse=False)), dict(objects=o, frames=f, keep=[11], block=[4, 2]), dict(objects=o, frames=f, keep=[11], block=[4, 2], dtk=0)], DISC)
        L = [np.minimum(z['pic'][0][..., :3] @ Y, np.percentile(full['pic'][0][..., :3] @ Y, 97)) for z in (full, few, stuck)]; e = [np.abs(x - L[0]).sum() / L[0].sum() for x in L[1:]]; self.assertLess(e[0], .8 * e[1]); self.assertLess(e[0], .12)
    def test_old_flow_map_turned_is_as_good(self):
        dt = 2 * np.pi / (d['P']['gm'] * d['P']['rd']**-1.5) / 1200; f = self.frames(8, dt=dt); a, b = run([dict(objects=[dict(kind='layer')], frames=f, keep=[7], block=[1, 1], few=dict(reuse=False), every=e) for e in (1, 4)], DISC); self.assertLess(np.abs(a['pic'] - b['pic']).sum() / a['pic'].sum(), .02)


class PathT(unittest.TestCase):
    """The table of light paths, seen through the shader: where the shadow ends and where the disc's far side appears."""
    def test_shadow_and_far_side(self):
        r = json.load(open(HERE + '/data/hole.json')); c = r['cam']; M = r['P']['M']; r0 = np.linalg.norm(c['eye']) / M; w = 401; q = dict(c, w=w, h=w); f = -np.array(c['eye']) / np.linalg.norm(c['eye']); rt = np.cross(f, [0, 0, 1.]); rt /= np.linalg.norm(rt); q.update(f=f.tolist(), r=rt.tolist(), u=np.cross(rt, f).tolist(), pix=.4 / w)
        a = run([dict(cam=q, objects=[dict(kind='layer')])], dict(discs=['hole'], jet=False, shells=[]))[0]; L = a['light'] @ Y; k = w // 2; up = np.array([L[k - i, k] for i in range(k)]); edge = np.arcsin(np.sqrt(27 * (1 - 2 / r0)) / r0)
        ang = np.arctan(np.arange(k) * .4 / w); self.assertEqual(up[ang < .97 * edge].max(), 0); self.assertGreater(up[(ang > .99 * edge) & (ang < 1.06 * edge)].max(), 0)     # black inside the winding path, the thin ring just outside
        # Straight up, the far side's inner edge: integrate that ray by small steps here and compare the angle at which it first shows.
        def meets(b_ang):
            u, v = 1 / r0, 0.; b = r0 * np.sin(b_ang) / np.sqrt(1 - 2 / r0); v = np.cos(b_ang) / b; er, et = -f, np.cross(rt, f); t, h = 0., .002; z = er[2]
            for _ in range(4000):
                g = lambda x, y: (y, 3 * x * x - x); k1 = g(u, v); k2 = g(u + .5 * h * k1[0], v + .5 * h * k1[1]); k3 = g(u + .5 * h * k2[0], v + .5 * h * k2[1]); k4 = g(u + h * k3[0], v + h * k3[1]); u += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]); v += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]); t += h; n = er[2] * np.cos(t) + et[2] * np.sin(t)
                if u > .5 or u <= 0: return 0
                if z > 0 >= n: return 1 / u
                z = n
            return 0
        rin = r['P']['rin'] / M; A = np.linspace(1.05 * edge, .19, 60); R = np.array([meets(x) for x in A]); want = A[np.argmax(R > rin)]; m = up.max(); dark = ang[(up < 1e-3 * m) & (ang > 1.03 * edge) & (ang < 2 * edge)]; self.assertAlmostEqual(dark.max(), want, delta=.05 * want)


class SmallT(unittest.TestCase):
    def test_cards_hold_the_same_picture(self):
        from small import pop
        for (k, px), (light, off, one, off1) in pop(['layer', 'sheet'], (20, 9)).items(): self.assertAlmostEqual(light, 1, delta=.07, msg='%s %d' % (k, px)); self.assertLess(off, .3)
    def test_tiny_ones_keep_their_light(self):
        from small import KIND, view
        o, mk, R, _ = KIND['sheet']; jobs = []; ar = []
        for px in (24, 5, 3, 1): c, a = view(R, px, int(2.6 * px + 24)); ar.append(a); jobs.append(dict(small=[dict(o, spread=.4 * R)], objects=[], frames=[dict(cam=c)] * 3, keep=[2], block=[1, 1], few=dict(reuse=False), plan=dict(fade=.01)))
        L = [z['pic'][0][..., :3].sum() * a for z, a in zip(run(jobs, mk), ar)]
        for x in L[1:]: self.assertAlmostEqual(x / L[0], 1, delta=.05)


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
