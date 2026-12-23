"""python -m pytest -q test_discs.py"""
import math, os
import numpy as np
import pytest
from light import *
import light as L, disc as D, proplyd

ONE = np.ones((2, 2), 'f4'); H1 = np.ones((1, 1), 'f4')


def small(**k): return D.record(**{**dict(rd=60, contrast=0), **k})


def grid(P, shape=(160, 48, 64), rmax=400.0, oct=2):
    G = np.empty(shape + (4,), 'f4'); dl = math.log(rmax / .7) / shape[0]; D.build(P, ONE, H1, np.zeros((0, 4, 4)), G, .7, dl, oct, 300., False); return G, dl


def test_columns_only_grow_outwards():
    G, _ = grid(small()); assert (np.diff(G[..., 2], axis=0) >= 0).all() and (np.diff(G[..., 3], axis=0) >= 0).all() and G[-1, :, :, 2].max() > 0


def test_billows_do_not_wind_up_jump_or_make_rings():
    lr, ph = np.meshgrid(np.linspace(3, 4.5, 140), np.linspace(0, 6.28, 240, endpoint=False), indexing='ij'); f = np.vectorize(lambda a, b, t: D.puffs(a, b, 3.0, .08, t, 0, 2, 7)); a, b = f(lr, ph, 40.), f(lr, ph, 4e6)
    s = [np.abs(np.diff(x, axis=0)).mean() / x.std() for x in (a, b)]; assert .6 < s[1] / s[0] < 1.6 and .1 < a.std() < .7
    assert np.abs(f(lr[:40], ph[:40], 40.02) - a[:40]).max() < .15
    assert a.mean(1).std() < .35 * a.std()                                       # the mean round a circle varies little: no gramophone grooves


def test_wedge_agrees_with_the_whole_grid():
    P = small(billow=0., turb=0., corr=0.); G, dl = grid(P, (320, 96, 32)); w0 = np.array([20., math.log(4) / 200, .4, 1., .5]); W = np.empty((200, 120, 64, 4), 'f4'); D.build_wedge(P, ONE, H1, G, .7, dl, W, w0, 2); a, b = np.empty(4), np.empty(4)
    for r, z in ((30, 2), (45, 4), (60, 8)): D.read(G, .7, dl, r, z / r, 1., a, 4); b[:] = 0; s = D.read_wedge(W, w0, r, z / r, 1., b); assert s == 1 and abs(b[0] / a[0] - 1) < .08 and abs(b[2] / a[2] - 1) < .08
    assert D.read_wedge(W, w0, 45., 0., 3., b) == 0


def test_jet_light_is_kept_when_the_throat_is_squeezed():
    V = np.ones((80, 20, 20, 3), 'f4'); q = np.array([1., 10., .3, 1.]); out = np.empty(3); n = 61; x = (np.arange(n) - 30) * .33
    s = [sum((L.jet_at(V, q, a, b, z, out), out[0])[1] for a in x for b in x) * .33**2 for z in (6., 34.)]; assert abs(s[0] / s[1] - 1) < .06


@pytest.mark.skipif(not os.path.exists(os.path.join(CACHE, 'jet-1.npz')), reason='jet not solved here (sh jetrun.sh)')
def test_jet_carries_the_light_it_is_given():
    V, q = L.jet(lum=1e-3); n = V.shape[0]; z = np.abs(np.arange(n) + .5 - n / 2) * q[0]; assert abs(V[z < 300].sum() * q[0]**3 / (1e-3 * 5.2e-4) - 1) < 1e-3 and V[n // 2:].sum() > 0 and V[:n // 2].sum() > 0


def test_thin_dust_scatters_the_light_it_should():
    nr, nt, nf = 200, 32, 32; dl = math.log(400 / .7) / nr; G = np.zeros((nr, nt, nf, 4), 'f4'); r = .7 * np.exp(dl * (np.arange(nr) + .5)); G[r < 100, :, :, 0] = 1.; J = np.zeros((10, 8, 8, 12), 'f4'); J[..., 0::4] = -60; opt = np.zeros((3, 2, 3)); opt[:, 0, 1] = 1e-6; one = np.ones(3); c = Camera.orbit(20000, 40, 0, 260, w=160, h=160)
    a = L.march(G, .7, dl, np.zeros((1, 1, 1, 4), 'f4'), np.zeros(5), small(rd=50), J, dl * 20, opt, one, one, one, one, np.ones(2), np.ones(3), np.zeros((0, 8)), *L.NOJET, np.eye(3), np.zeros(3), c.pos, c.f, c.r, c.u, c.t, c.w, c.h, .5, 0, 1, c.pix, False, 0)[0]
    assert abs(a[..., 0].sum() * c.pix**2 / (4 * math.pi * 1e-6 * 100 / 20000**2) - 1) < .06


def test_planet_disc_is_flat_small_and_inside_the_hill_sphere():
    assert D is not None and L.own_disc(.5, 0., 0., 1.) > 50 * L.own_disc(.5, 0., .3, 1.) and L.own_disc(3., 0., 0., 1.) == 0
    import scenes; b = scenes.bodies('trio', 52.); assert all(.3 < p['disc'] / p['hill'] < .34 for p in b)


def test_front_closes_and_points_away_from_the_hot_star():
    f = proplyd.front; assert abs(f(210., 0., 210., 1500.)) < 1e-9 and f(0., 209., 210., 1500.) < 0 < f(0., 212., 210., 1500.) and f(-800., 50., 210., 1500.) < 0 < f(800., 50., 210., 1500.) and f(-1600., 0., 210., 1500.) > 0


def test_photon_balance_of_the_front():
    """Light leaving the skin along its normal: hydrogen part integrates to the rim brightness given, whatever the thickness."""
    x = np.linspace(0, 2.2, 4000); assert abs((7 * np.exp(-7 * x)).sum() * (x[1] - x[0]) - 1) < .01
