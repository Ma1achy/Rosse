"""Light and clouds, on small blocks with made-up weather, and on the real pages where they are stored."""
import os, sys
import numpy as np, pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import scene as SC, model as M
def even(a0=.8, a1=.7, a2=.6, storm=0., dye=.5):
    def f(n, cell): p = np.zeros((n, n, 8), 'f4'); p[..., 0], p[..., 1], p[..., 2], p[..., 3], p[..., 4], p[..., 5], p[..., 7] = a0, a1, a2, storm, dye, .4, 1.; return p
    return f
B = ((128, 1.5, 88, 64, 44), (128, 6., 60, 64, 40))
@pytest.fixture(scope='module')
def S(): return SC.Scene('jupiter', sun=(50, 120), blocks=B, pages=even(), rounds=30, verbose=False)
def test_light_is_kept():
    """In = out at the top + out below + taken. Stopped above the glowing deep, whose own heat at 0.69 um is so much more than sunlight that its rounding would hide the sum."""
    s = SC.Scene('jupiter', sun=(50, 120), blocks=B, pages=even(), rounds=30, verbose=False, zdeep=-220.); i, top, bot, took = s.budget(); assert np.allclose(top + bot + took, i, rtol=.003)
def test_all_starlight_is_met(S): i = S.budget()[0]; assert np.allclose(i, S.Ecol * S.sun[2], rtol=.01)          # and no more than arrives, though cloud is ragged inside a cell
def test_albedo_like_the_planet(S): a = S.budget()[1] / S.budget()[0]; assert .35 < a[1] < .62 and .5 < a[4] < .75 and a[7] > a[1]
def test_against_photons():
    """Same voxels, one photon at a time (photons.py). In space and in the first gap the solver holds; far below broken cloud it is known to be too bright."""
    import photons; (_, up, ours, z, t, o), = photons.compare(9000, bands=(4,), lz=66); assert abs(ours / up - 1) < .15; at = lambda f, h: np.interp(h, z, f); assert abs(at(o, 60) / at(t, 60) - 1) < .12 and abs(at(o, -5) / at(t, -5) - 1) < .3 and at(o, -80) / at(t, -80) < 2.8
def test_clear_gas_against_photons():
    import photons; (_, up, ours, z, t, o), = photons.compare(9000, amounts=(0., 0., 0.), bands=(4,)); assert abs(ours / up - 1) < .06 and np.abs(np.interp([60, 15, -35, -80], z, o) / np.interp([60, 15, -35, -80], z, t) - 1).max() < .1
def test_same_clouds_from_far_and_near():
    """Straight down from heights each a third lower, framed on the same ground: the picture must stay the same picture."""
    def pages(n, cell):
        a = (np.arange(n) + .5 - n / 2) * cell; x, y = np.meshgrid(a, a); f = np.sin(x / 61 + 1.3 * np.sin(y / 47)) * np.cos(y / 53 + np.sin(x / 83)); p = even()(n, cell); p[..., 0] = np.clip(.55 + .5 * f, 0, 1.1); p[..., 4] = 1. - .7 * f; return p
    s = SC.Scene('jupiter', sun=(50, 120), blocks=((256, 1.5, 88, 128, 44), (192, 5., 48, 96, 40)), pages=pages, rounds=12, verbose=False); im = []; h = 4000.
    while h > 420: im.append(s.raw(72, 72, z=h, pitch=-90, fov=2 * np.degrees(np.arctan(110. / h)), spp=8)[..., 4]); h /= 1.5
    from scipy.ndimage import gaussian_filter as g; im = [g(i, 1.5) for i in im]
    for a, b in zip(im[:-1], im[1:]): assert np.corrcoef(a.ravel(), b.ravel())[0, 1] > .9 and abs(a.mean() / b.mean() - 1) < .04
def test_no_leap_through_a_deck():
    """Coarse steps may be grainy, but no ray may pass a closed deck unseen."""
    s = SC.Scene('jupiter', sun=(50, 120), blocks=B, pages=even(1.1, 1.1, 1.1), rounds=8, verbose=False); a = s.raw(96, 54, z=900., pitch=-60, fov=12, spp=1, q=1.5); assert np.percentile(a[..., 17], 99.9) < np.median(a[..., 17]) + 60
def test_gets_darker_and_blue_goes_first(S):
    z = np.array([10., -10., -40., -100., -200., -330.]); o = S.probe(1, 0., 0., z)[:, :8] / S.Ecol; assert (np.diff(o[1:4, 4]) < 0).all() and o[3, 0] / o[3, 4] < .8 * o[0, 0] / o[0, 4]
def test_same_answer_on_one_core(S):
    a = S.raw(64, 36, z=40., pitch=-20, spp=1); os.environ['ROSSE_THREADS'] = '1'; b = S.raw(64, 36, z=40., pitch=-20, spp=1); del os.environ['ROSSE_THREADS']; assert np.array_equal(a, b)
def test_coarse_block_holds_the_mean():
    s = SC.Scene('jupiter', sun=(50, 120), blocks=((256, .75, 132, 64, 44), (256, 3., 132, 64, 44), (128, 7., 48, 64, 40)), pages=even(storm=.0), rounds=3, verbose=False); g = np.random.default_rng(1); z = np.linspace(s.zb, s.zt, 120); P = g.uniform(-75, 75, (900, 2)); m = [np.mean([s.probe(l, a, b, z)[:, 16:19].sum(0) for a, b in P], 0) for l in range(3)]; assert np.allclose(m[0], m[1], rtol=.2); assert np.allclose(m[0], m[2], rtol=.4)
def test_flash_lights_cloud():
    s = SC.Scene('jupiter', sun=(-25, 120), blocks=((128, 1.5, 88, 64, 44), (128, 6., 60, 64, 40)), pages=even(), rounds=6, verbose=False); s.flash(0, 40, -35); a = s.raw(64, 36, y=-30, z=-5, fov=70, spp=1)[..., 4].mean(); b = s.raw(64, 36, y=-30, z=-5, fov=70, spp=1, flash=[1.])[..., 4].mean(); assert b > 50 * max(a, 1e-12)
def test_deep_gas_glows():
    s = SC.Scene('jupiter', sun=(-25, 120), blocks=((64, 3., 88, 32, 44),), pages=even(), rounds=20, verbose=False, zdeep=-480.); k = -410.; a = s.raw(32, 18, z=k, spp=1)[..., :8].mean((0, 1)); B_ = M.planck(M.LAM, s.kelvin(k)); assert a[7] > 5 * a[4] and .3 < a[7] / B_[7] < 3
