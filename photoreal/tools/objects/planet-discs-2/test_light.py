import math
import numpy as np
import light as L
import volume as V


def test_latitude_map_is_inverted():
    for a in np.linspace(-1.5, 1.5, 31):
        u = V.u_fast(a); assert abs(math.pi / 2 * (V.LATK * u + (1 - V.LATK) * u**3) - a) < 2e-4


def test_thin_ball_scatters_the_light_it_should():
    """Equal thin dust inside 100 au: scattered flux far away = L tau / (4 pi d^2) for even scattering."""
    nr, nt, nf = 200, 32, 32; r0 = 0.7; dl = math.log(400 / r0) / nr; G = np.zeros((nr, nt, nf, 4), 'f4'); r = r0 * np.exp(dl * (np.arange(nr) + .5)); G[r < 100, :, :, 0] = 1.0
    J = np.zeros((10, 8, 8, 12), 'f4'); J[..., 0::4] = -60; opt = np.zeros((3, 2, 3)); opt[:, 0, 1] = 1e-6; P = np.zeros(len(V.NAMES)); P[V.RD] = 50; one = np.ones(3); o2 = np.ones((2, 2), 'f4')
    c = L.Camera.orbit(20000, 40, 0, 260, w=160, h=160)
    a, cl, n = L.march(G, r0, dl, P, o2, o2, J, r0, dl * 20, opt, one, one, one, one, np.ones(2), np.ones(4), np.zeros((0, 8)), np.zeros((0, 8)), c.pos, c.f, c.r, c.u, c.t, c.w, c.h, 1.0, 0.7, 1e9, 0, 1, c.pix, False)
    flux = a[..., 0].sum() * c.pix**2; want = 4 * math.pi * 1e-6 * 100 / 20000**2                # light at 1 au is 4 pi
    assert abs(flux / want - 1) < 0.05


def test_lumps_never_wind_up_or_jump():
    lr, ph = np.meshgrid(np.linspace(3, 4.5, 160), np.linspace(0, 1, 100), indexing='ij'); f = np.vectorize(lambda a, b, t: V.lumps(a, b, 1.0, 0.08, t, 0, 3, 7))
    a, b = f(lr, ph, 40.0), f(lr, ph, 4.0e6); s = [np.abs(np.diff(x, axis=0)).mean() / x.std() for x in (a, b)]
    assert 0.7 < s[1] / s[0] < 1.4 and 0.1 < a.std() < 0.6
    assert np.abs(f(lr, ph, 40.0 + 0.02) - a).max() < 0.1


def test_pebbles_of_shadow_run_outward():
    """The column table is a running sum: behind a clump every cell is darker, beside it none."""
    G = np.zeros((60, 16, 16, 4), 'f4'); P = np.zeros(len(V.NAMES)); P[V.RD] = 1; P[V.RS] = 1; P[V.RIN] = .1; P[V.HIN] = .05; m = np.ones((2, 2), 'f4')
    st = V.streamer(50, 0.3, 0.2, 0.2, 1e-5)[None]; V.build(P, m, np.ones((1, 1), 'f4'), st, G, 1.0, 0.1, 1, 1.0); assert (np.diff(G[..., 2], axis=0) >= 0).all() and G[-1, ..., 2].max() > 0
