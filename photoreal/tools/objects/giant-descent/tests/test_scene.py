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
def test_light_is_kept(S):
    i, top, bot, took = S.budget(); assert np.allclose(top + bot + took, i, rtol=.012)
def test_all_starlight_is_met(S): i = S.budget()[0]; assert np.allclose(i, S.Ecol * S.sun[2], rtol=.03)
def test_albedo_like_the_planet(S): a = S.budget()[1] / S.budget()[0]; assert .2 < a[1] < .5 and .35 < a[4] < .7 and a[7] > a[1]
def test_even_white_layer_against_exact():
    """Two-stream, Eddington: a layer that takes nothing sends back what does not come out below."""
    s = SC.Scene('jupiter', sun=(50, 120), blocks=B, pages=even(1., 1., 1.), rounds=30, verbose=False); i, top, bot, took = s.budget(); r = (top / i)[4]; assert .4 < r < .85
def test_gets_darker_and_blue_goes_first(S):
    z = np.array([10., -10., -40., -100., -200., -330.]); o = S.probe(1, 0., 0., z)[:, :8] / S.Ecol; assert (np.diff(o[1:4, 4]) < 0).all() and o[3, 0] / o[3, 4] < .8 * o[0, 0] / o[0, 4]
def test_same_answer_on_one_core(S):
    a = S.raw(64, 36, z=40., pitch=-20, spp=1); os.environ['ROSSE_THREADS'] = '1'; b = S.raw(64, 36, z=40., pitch=-20, spp=1); del os.environ['ROSSE_THREADS']; assert np.array_equal(a, b)
def test_coarse_block_holds_the_mean():
    s = SC.Scene('jupiter', sun=(50, 120), blocks=((256, .75, 132, 64, 44), (256, 3., 132, 64, 44), (128, 12., 48, 64, 40)), pages=even(storm=.0), rounds=3, verbose=False); g = np.random.default_rng(1); z = np.linspace(s.zb, s.zt, 120); P = g.uniform(-75, 75, (900, 2)); m = [np.mean([s.probe(l, a, b, z)[:, 16:19].sum(0) for a, b in P], 0) for l in range(3)]; assert np.allclose(m[0], m[1], rtol=.2); assert np.allclose(m[0], m[2], rtol=.4)
def test_flash_lights_cloud():
    s = SC.Scene('jupiter', sun=(-25, 120), blocks=((128, 1.5, 88, 64, 44), (128, 6., 60, 64, 40)), pages=even(), rounds=6, verbose=False); s.flash(0, 40, -35); a = s.raw(64, 36, y=-30, z=-5, fov=70, spp=1)[..., 4].mean(); b = s.raw(64, 36, y=-30, z=-5, fov=70, spp=1, flash=[1.])[..., 4].mean(); assert b > 50 * max(a, 1e-12)
def test_deep_gas_glows():
    s = SC.Scene('jupiter', sun=(-25, 120), blocks=((64, 3., 88, 32, 44),), pages=even(), rounds=20, verbose=False, zdeep=-480.); k = -410.; a = s.raw(32, 18, z=k, spp=1)[..., :8].mean((0, 1)); B_ = M.planck(M.LAM, s.kelvin(k)); assert a[7] > 5 * a[4] and .3 < a[7] / B_[7] < 3
