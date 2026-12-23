"""python3 -m unittest test_psf     known limits of the reference (about 40 s)"""
import unittest, numpy as np, psf as M
flat = lambda x, y, p: np.ones(np.shape(x) + (3,)) * np.array([1., 2., 3.])
def ramp(x, y, p): return np.stack([1 + .01 * x, 1 + .02 * y, 2 + .01 * (x + y)], -1)
P = M.gaussian([4., 3., 2.], 10)
class Limits(unittest.TestCase):
    def test_kernels(s):
        for k in (P, M.moffat([4, 3, 2], 10), M.spiked([4, 3, 2], 20)): np.testing.assert_allclose(k.sum((1, 2)), 1); np.testing.assert_allclose(k, k[:, ::-1, ::-1], atol=1e-12)
        np.testing.assert_allclose(M.variance(P) * 8 * np.log(2), [16, 9, 4], rtol=2e-3)
        s.assertAlmostEqual(float(M.variance(M.spline())), 1 / 3, delta=2e-3)
    def test_today_blur_width(s):
        """held at s = 2: the block 1/3, the bilinear step at whole pixels 3/4; the first frame's tent adds s^2/2 = 2 px^2"""
        s.assertAlmostEqual(float(M.variance(M.rebuild_kernel(2))), 13 / 12, delta=.04); s.assertAlmostEqual(float(M.variance(M.rebuild_kernel(2, True))), 37 / 12, delta=.04)
    def test_pixel_box_once(s): np.testing.assert_allclose(M.variance(M.with_pixel(P)) - M.variance(P), 1 / 12, atol=.011)
    def test_flat_stays_flat(s):
        """correct normalisation: even light comes out even, exactly, whatever the rays"""
        for n, f in M.VERSIONS.items():
            for fr in (1, 4): np.testing.assert_allclose(f(flat, P, 32, 32, 4, fr)[8:-8, 8:-8], np.broadcast_to([1., 2., 3.], (16, 16, 3)), rtol=1e-3, err_msg=n)
    def test_ramp_unbiased(s):
        """a slope is not moved or bent"""
        y, x = np.mgrid[:48, :48] + .5; t = ramp(x, y, 0)[12:-12, 12:-12]
        for n, f in M.VERSIONS.items(): s.assertLess(abs(float((f(ramp, P, 48, 48, 2, 16)[12:-12, 12:-12] / t - 1).mean())), 4e-3, n)
    def test_all_reach_truth(s):
        """many rays: each version against the light under the true spread. Today is left with the blur it adds itself."""
        r = np.random.default_rng(3); L = np.repeat(np.repeat(r.random((64, 64, 3)) ** 4, 4, 0), 4, 1); D = M.Dense(L, 4, 8); T = D.truth(P); e = {n: M.error(f(D, P, 48, 48, 1, 256), T, 6) for n, f in M.VERSIONS.items()}
        for n, lim in dict(B=.08, C=.005, E=.01, F=.03, H=.03).items(): s.assertLess(e[n], lim, (n, e))    # B is still noisy at 256 rays a pixel
    def test_finish(s):
        """P = A * B: exact when P is wide; never negative; never sharpens when P is narrow"""
        for w, lim in ((6., .004), (3., .02)): B, miss = M.finish(M.gaussian([w], 12), M.spline()); s.assertLess(float(miss[0]), lim); s.assertGreaterEqual(float(B.min()), 0); s.assertAlmostEqual(float(B.sum()), 1)
        B, miss = M.finish(M.with_pixel(M.gaussian([.3], 4)), M.rebuild_kernel(2)); s.assertGreater(float(miss[0]), .2); s.assertGreater(float(B.max()), .95)
    def test_gaussian_variances_subtract(s):
        a, p = M.gaussian([3.], 12)[0], M.gaussian([6.], 24); B, m = M.finish(p, a); s.assertAlmostEqual(float(M.variance(B[0], 1)), (36 - 9) / (8 * np.log(2)), delta=.06)
    def test_noise_law(s):
        """white light, N rays under the spread. B: variance / rays aimed at a pixel. C: s^2 / Neff, independent of the pixel."""
        f = lambda x, y, p: 1 + np.random.default_rng(int(abs(np.sum(x)) * 1e3) % 2 ** 32).normal(size=np.shape(x) + (1,)); Q = M.gaussian([6.], 14)
        b = float(np.std([M.aimed(f, Q, 40, 40, 1, 1, i, )[..., 0] for i in range(3)])); c = float(np.std([M.spread(f, Q, 40, 40, 1, 1, i)[..., 0] for i in range(3)])); s.assertAlmostEqual(b, 1, delta=.06); s.assertAlmostEqual(c / float(M.neff(M.with_pixel(Q))[0]) ** -.5, 1, delta=.12)
if __name__ == '__main__': unittest.main()
