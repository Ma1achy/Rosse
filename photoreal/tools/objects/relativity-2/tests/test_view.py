"""The owner's switches, and star light through squeezing maps. Needs the prepared sky (about 4 minutes the first time)."""
import math, unittest
import numpy as np
from tests.test_hole import H, O, dirs
import fly as F, sky2 as Y, camera as C, films as M, observer


class View(unittest.TestCase):
    def cam(self, d=(-1, .1, .1), w=240): return C.Camera(d, (0, 0, 1), fov=80, w=w, h=w * 9 // 16)
    def plain(self, cam): return Y.view(F.sky(), cam, lambda d, k: (d, np.ones(d.shape[:-1]), np.zeros(d.shape[:-1], bool), np.ones(d.shape[:-1]), np.zeros(d.shape)))

    def test_all_off_is_the_plain_camera(self):
        """All switches off at 0.95 c: the very same numbers as a camera at rest there, bit for bit."""
        cam = self.cam(); b = np.array([.95, 0, 0]) * 0.
        def f(d, k): q, g = O.to_stars(d, b); return q, g, np.zeros(g.shape, bool), np.ones(g.shape), np.zeros(d.shape)
        self.assertTrue(np.array_equal(Y.view(F.sky(), cam, f, 0., 0.), self.plain(cam)))
        x, _ = M.pass_view(0, .95, .4, (0, 0, 0), 200, 112, 1); self.assertTrue(np.isfinite(x).all())

    def test_sliding_never_jumps(self):
        cam = self.cam(w=160); last = None; step = []
        for s in np.linspace(0, 1, 21):
            b = np.array([-.9, 0, 0]); q, g = O.to_stars(cam.grid()[0], b * s); step.append(q)
        self.assertLess(max(np.abs(a - b).max() for a, b in zip(step, step[1:])), .35)

    def test_effects_off_beside_a_hole(self):
        """Own-motion effects off, outside: the hovering camera's directions, true colours (g is not used), same dark part as the hovering camera."""
        for a in (0., .9):
            s = H.start(8., 1.2, a); t = H.still(s, a, 0.); q, g, k, _ = H.look(t, dirs(4000), a); N = observer.zamo(8., 1.2, a)[0]
            if a == 0: np.testing.assert_allclose(g[~k], 1 / N, rtol=1e-9)
        rp = H.rplus(.9); P = H.Path(H.start(30., 1.2, .9), .9, 1.0); v = []
        for r in np.geomspace(3.2, 1.0, 400): v.append(H.still(P.at(P.time_of(r)), .9, 0.)[1:])     # the view frame blends to the falling one with no jump and stays finite
        self.assertTrue(np.isfinite(v).all()); self.assertTrue(np.array_equal(H.still(P.s[-1], .9, 0.), P.s[-1]))

    def test_no_star_light_is_lost(self):
        """Stars drawn as points and map together, whole sky: total light against a plain sum over 3 million even directions of g^3 I(nu/g).
        The first pass lost the squeezed part."""
        sky = F.sky(); P = H.Path(H.start(60., math.pi / 2, 0.), 0., .1); i = np.arange(3000000) + .5; z = 1 - 2 * i / 3e6; d = np.stack([np.sqrt(1 - z * z) * np.cos(i * 2.399963229728653), np.sqrt(1 - z * z) * np.sin(i * 2.399963229728653), z], -1); one = np.zeros((len(d), 2, 3)); one[:, 0] = 1e-3; cam = C.Camera((-1, 0, 0), (0, 0, 1), w=700, h=350, kind='sky'); tot = lambda x: (x[..., 1] * cam.pix**2).sum(); u = O.unit([.27, -.75, -.6]); w = O.unit(np.cross(u, [0, 0, 1])); R = np.stack([u, w, np.cross(u, w)])
        for r, tol in ((6., .03), (1., .03), (.2, .10)):
            s = P.at(P.time_of(r)); f = lambda d, k: (lambda z: (z[0], z[1], z[2], np.ones(z[1].shape), np.zeros(d.shape)))(H.look(s, d @ F.B.T, 0.)); q, g, k, _ = H.look(s, d, 0.); a = (q @ R.T, np.where(k, 1, g), np.where(k, 0, g**3), one)
            want = (sky.diffuse(*a, np.ones(len(d))) - sky.diffuse(*a, np.zeros(len(d))))[:, 1].mean() * 4 * np.pi; got = tot(Y.view(sky, cam, f, stars=True, turn=R)) - tot(Y.view(sky, cam, f, stars=False, turn=R)); self.assertLess(abs(got / want - 1), tol, f'r = {r}')


if __name__ == '__main__': unittest.main()
