"""The slower reference for pairs: each metric against a limit that is known exactly."""
import math
import numpy as np
import numeric as N, truth as T

RNG = np.random.default_rng(8)


def fan(n, half): s = RNG.uniform(-half, half, (n, 2)); d = np.c_[-np.ones(n), s]; return d / np.linalg.norm(d, axis=1)[:, None]
def ang(a, b): return 2 * np.arcsin(np.linalg.norm(a - b, axis=-1) / 2)


def test_held_apart_pair_is_vacuum():
    """Weyl's equations: U harmonic, k_r = r(U_r^2 - U_z^2), k_z = 2 r U_r U_z. Then the metric solves Einstein's."""
    P = np.array([.6, -4., .4, 5., 0.]); h = 1e-4
    f = lambda r, z: [.5 * math.log(q.real) for q in N._weyl(P, complex(r), 0j, complex(z))]
    for r, z in ((1., 0.3), (3., -6.), (.5, 5.6), (8., 2.)):
        dr = (np.array(f(r + h, z)) - f(r - h, z)) / 2 / h; dz = (np.array(f(r, z + h)) - f(r, z - h)) / 2 / h
        l = (f(r + h, z)[0] + f(r - h, z)[0] + f(r, z + h)[0] + f(r, z - h)[0] - 4 * f(r, z)[0]) / h**2 + dr[0] / r
        assert abs(l) < 1e-6 and abs(dr[1] - r * (dr[0]**2 - dz[0]**2)) < 1e-7 and abs(dz[1] - 2 * r * dr[0] * dz[0]) < 1e-7


def test_one_hole_in_each_form():
    r = 20.; d = fan(300, .5); st, D, _ = T.sky(r, math.pi / 2, d); k = st == 0
    a = N.trace(N.WEYL, [1., 0., 1e-9, 1e4], [math.sqrt(r * r - 2 * r), 0, 0], d, rout=1e8, cap=1e-4, tol=1e-10)
    # static viewer: the medium is conformally flat, so coordinate axes serve
    b = N.trace(N.MEDIUM, [1., 0, 0, 0, 0., 0, 0, 0], [.5 * (r - 1 + math.sqrt(r * r - 2 * r)), 0, 0], d, rout=1e8, cap=.505, tol=1e-10)
    for q in (a, b): assert ((q[0] == 0) == k).all() and np.median(ang(q[1], D)[k]) < 1e-7 and ang(q[1], D)[k].max() < 1e-5


def test_pair_code_with_one_hole_still_and_moving():
    """The superposed form with a massless partner is one Kerr-Schild hole: check it still, then boost the same photons
    (a Lorentz map of coordinates) into the frame where that hole crosses at 0.2 c."""
    r = 20.; d = fan(200, .5); st, D, _ = T.sky(r, math.pi / 2, d); k = st == 0; R = 1e7
    P0 = np.array([1., 1., 0., 0., 2 * R, 0., 0., 1.]); x = np.array([-R + r, 0, 0]); q = N.trace(N.PAIR, P0, x, d, u=[1., 0, 0, 0], rout=1e10, cap=2.0005, blow=1e4)
    assert ((q[0] == 0) == k).all() and np.median(ang(q[1], D)[k]) < 1e-6 and ang(q[1], D)[k].max() < 1e-4
    v = .2; g = 1 / math.sqrt(1 - v * v); P = np.array([1., 1., 0., 0., 2 * R, 0., v / R, 1.])      # the hole at angle pi moves along -y
    u, E, G = N.tetrad(N.PAIR, P0, x, np.array([1., 0, 0, 0])); p = (u - d @ E) @ G; Y = np.zeros((len(d), 8)); Y[:, 1:4] = x
    Y[:, 4] = g * (p[:, 0] + v * p[:, 2]); Y[:, 5] = p[:, 1]; Y[:, 6] = g * (p[:, 2] + v * p[:, 0]); Y[:, 7] = p[:, 3]
    s, F, _ = N._run(N.PAIR, P, Y, 1e-9, 3 * R, 1.95, 1e3)
    # velocities back to the hole's frame, which moves along -y
    w = 1 + v * -F[:, 1] * -1; n = np.c_[F[:, 0] / g, F[:, 1] + v * -1, F[:, 2] / g] / w[:, None]; n /= np.linalg.norm(n, axis=1)[:, None]
    m = (s == 0) & k; assert (s == 0).sum() == k.sum() and np.median(ang(n, D)[m]) < 2e-6
