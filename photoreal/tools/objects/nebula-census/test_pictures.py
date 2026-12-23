"""Faults that pictures once showed: python -m unittest discover tools/objects/nebula-census   (from photoreal/; needs g++, NumPy, SciPy, Pillow)"""
import os, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from picture import colours, develop, erg

def scene(path, regions=(), young=()):
    """A disc without clouds or ripples: an even gas field, starlight of scale length 1 kpc, thin gas, and what is given."""
    u = np.zeros(32); u[:4] = 1; u[5] = 1; nr, npx, rmax = 16, 32, 8.
    m = np.zeros((nr * npx, 5)); m[:, 0] = .5; m[:, 1] = .5; m[:, 2:4] = 60
    head = np.zeros(16); head[:3] = nr, npx, rmax; head[3] = len(regions); head[8] = len(young); head[9] = 1000; head[10] = 1e9; head[12] = 100; head[14] = 1
    np.concatenate([u, np.tile(np.eye(3).ravel(), 16), np.ones(16), np.zeros(48), np.zeros(16384), head, m.ravel(), np.ravel(regions), np.ravel(young)]).astype('f4').tofile(path)

# Faint young groups all over the disc: the thin gas is lit by what they lose.
HAZE = [(r * np.cos(2.4 * i), r * np.sin(2.4 * i), 0, 12, 1e-3, 3) for i in range(600) for r in (2400 * np.sqrt((i + .5) / 600),)]

class Light(unittest.TestCase):
    def test_bright_stars_stay_finite(self):
        # 2e5 Lsun in a pixel times 3.83e33 erg/s is past the largest 32-bit float: the glare spread that infinity into a black square.
        f = np.ones((64, 64, 7), 'f4'); f[32, 32, 4:] = 2e5
        for kind in ('visible', 'lines'):
            a = colours(f, kind); self.assertTrue(np.isfinite(a).all()); im = develop(a, .1); self.assertGreater(int(im.min()), 0)
        self.assertGreater(int(develop(colours(f, 'visible'), .1)[32, 32].min()), int(develop(colours(f, 'visible'), .1)[0, 0].max()))
    def test_a_light_that_is_no_number_is_refused(self):
        for bad in (np.inf, np.nan):
            f = np.ones((32, 32, 3), 'f4'); f[3, 3] = bad
            with self.assertRaises(ValueError): develop(f, 1.)
    def test_label_of_a_giant(self): self.assertEqual(erg(np.float32(400)), '4e+38 erg/s')

class Tilt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory(); cls.exe = cls.dir.name + '/render'
        subprocess.run(['g++', '-O2', '-fopenmp', '-I', HERE + '/../../remnants', '-o', cls.exe, HERE + '/render.cpp'], check=True)
    @classmethod
    def tearDownClass(cls): cls.dir.cleanup()
    def view(self, inc, n=160, px=85, young=HAZE):
        d = self.dir.name; scene(d + '/s.bin', young=young); subprocess.run([self.exe, d + '/s.bin', d + '/o.f32', str(n), str(n), str(px), '0', '0', str(inc), '60'], check=True, stderr=subprocess.DEVNULL)
        return np.fromfile(d + '/o.f32', 'f4').reshape(n, n, 7)
    def shape(self, a, px=85):
        n = len(a); g = (np.arange(n) + .5 - n / 2) * px; w = a / a.sum(); return np.sqrt((w.sum(0) * g ** 2).sum()), np.sqrt((w.sum(1) * g ** 2).sum())
    def test_starlight_and_gas_and_clusters_share_one_view(self):
        # A ring of young groups at 3 kpc over a smooth disc: at every tilt both layers narrow by the cosine.
        p = np.linspace(0, 2 * np.pi, 24, endpoint=False); ring = [(3000 * np.cos(t), 3000 * np.sin(t), 0, 12, 1e7, 3) for t in p]
        for inc in (0, 45, 60):
            smooth = self.view(inc); both = self.view(inc, young=ring + HAZE); groups = both[..., 5] - smooth[..., 5]; want = np.cos(np.radians(inc))
            for a, slack in ((smooth[..., 5], .06), (smooth[..., 0], .08), (np.maximum(groups, 0), .03)): x, y = self.shape(a); self.assertAlmostEqual(y / x, want, delta=slack)
    def test_tilt_keeps_the_light(self):
        a, b = (self.view(i)[..., 0].sum() for i in (0, 45)); self.assertAlmostEqual(b / a, 1, delta=.1)
    def test_young_groups_are_flat(self):
        # An old, wide group is as thin as its layer: seen from the side it is a streak, not a ball.
        a = self.view(75, n=200, px=10, young=[(0, 0, 0, 120, 100, 60)])[..., 5] - self.view(75, n=200, px=10)[..., 5]; x, y = self.shape(np.maximum(a, 0), 10); self.assertLess(y / x, .5)
if __name__ == '__main__': unittest.main()
