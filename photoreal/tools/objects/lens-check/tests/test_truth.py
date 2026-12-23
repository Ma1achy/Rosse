"""The reference against itself by other roads: arbitrary precision, series, a separate integrator, limits."""
import math
import mpmath as mp
import numpy as np
import numeric as N, truth as T

RNG = np.random.default_rng(4)


def ball(n): d = RNG.normal(size=(n, 3)); d[np.abs(d[:, 0]) < 1e-4, 0] = .1; return d / np.linalg.norm(d, axis=1)[:, None]
def ang(a, b): return 2 * np.arcsin(np.linalg.norm(a - b, axis=-1) / 2)


def test_elliptic_functions():
    for m in (.7, -3., .999, 1e-9):
        for ch in (-2.2, .3, 1.5, 4.0, 11.):
            f, p = T.F_Pi(ch, m, .3)
            assert abs(f - mp.ellipf(ch, m)) < 1e-11 * abs(f) and abs(p - mp.ellippi(.7, ch, m)) < 1e-9 * abs(p) and abs(T.amplitude(f, m) - ch) < 1e-10


def test_two_forms_agree_without_spin():
    d = ball(20000)
    for r0 in (1000., 30., 6., 3.01, 2.1):
        st, D, _ = T.sky(r0, math.pi / 2, d); b = T.impact(r0, np.arccos(-d[:, 0])); inw = d[:, 0] < 0
        A = np.where(inw, T.sweep(b, r0, True), np.where((b > 27**.5) & (r0 < 3), np.nan, T.sweep(b, r0, False)))
        assert ((st == 0) == np.isfinite(A)).all()
        e = d[:, 1:] / np.hypot(d[:, 1], d[:, 2])[:, None]; k = st == 0; E = np.c_[np.cos(A), np.sin(A)[:, None] * e]; assert ang(E, D)[k].max() < 2e-7


def test_far_series():
    for b in (1e3, 1e4): assert abs(T.sweep(b, 1e12, True) - math.pi + b / 1e12 - T.bend_series(b)) < 30 * (b / 5)**-5 + 1e-10


def test_strong_limit():
    """Darwin 1959: bend -> ln[216(7 - 4 sqrt3)/(b/bc - 1)] - pi."""
    for e in (1e-5, 1e-7): assert abs(T.sweep(math.sqrt(27) * (1 + e), 1e13, True) - 2 * math.pi - (math.log(216 * (7 - 4 * math.sqrt(3)) / e) - 2 * math.pi)) < 2 * e * abs(math.log(e)) * 5 + 2e-9


def kerr_state(r, th, a, Q, s):
    """Kerr-Schild momentum of the photon seen along s, from its constants: p = grad(-t E + phi L + theta p_th + r p_r)."""
    lam, eta, w = T.constants(r, th, a, Q, s); D = r * r - 2 * r + a * a + Q * Q; S = r * r + a * a * math.cos(th)**2
    pr = -s[0] * w * math.sqrt(S / D); pt = -s[1] * w * math.sqrt(S); s2 = math.sqrt(1 - a * a - Q * Q); rp, rm = 1 + s2, 1 - s2
    tb = lambda r: (2 * rp - Q * Q) / (rp - rm) * math.log(r - rp) - (2 * rm - Q * Q) / (rp - rm) * math.log(r - rm)
    pb = lambda r: a / (rp - rm) * math.log((r - rp) / (r - rm))
    def bl(x):
        b = x @ x - a * a; r = math.sqrt(.5 * (b + math.sqrt(b * b + 4 * a * a * x[2]**2))); return r, math.acos(x[2] / r), math.atan2(x[1], x[0]) - math.atan2(a, r)
    # ingoing: x + iy = (r + ia) e^{i psi} sin th, psi = phi_BL + pb(r), t_KS = t_BL + tb(r)
    x = N.kerr_zamo(r, th, a, Q); r1, t1, f1 = bl(x); assert abs(r1 - r) < 1e-9 * r and abs(math.remainder(f1 - pb(r), 2 * math.pi)) < 1e-9
    f = lambda x: (lambda q: tb(q[0]) + lam * (q[2] - pb(q[0])) + pt * q[1] + pr * q[0])(bl(x))
    h = 1e-4; I = np.eye(3) * h; g = [(8 * (f(x + v) - f(x - v)) - f(x + 2 * v) + f(x - 2 * v)) / 12 / h for v in I]
    return np.array([0, *x, -1, *g])


def test_spin_and_charge_against_hamilton():
    for r, th, a, Q in ((10., 1.2, .9, 0.), (6., .5, .998, 0.), (30., 1.5, .5, 0.), (8., 1.0, 0.6, .7), (12., 1.3, 1e-9, .9), (3., .8, .9, 0.)):
        d = ball(60); Y = []; K = []
        for s in d:
            st, *_ = T.sky1(r, th, a, Q, s); K.append(st == 0); Y.append(kerr_state(r, th, a, Q, s))
        P = np.array([1., a, Q, 0]); H = [abs(N.H2(N.KN, P, *[complex(v) for v in y]).real) for y in Y]; assert max(H) < 1e-7
        st, D, _ = N._run(N.KN, P, np.array(Y), 1e-11, 1e8, (1 + math.sqrt(1 - a * a - Q * Q)) * 1.0005, 1e4)
        E = np.array([T.sky1(r, th, a, Q, s)[1:4] for s in d]); K = np.array(K); assert ((st == 0) == K).all(); assert np.median(ang(D, E)[K]) < 1e-7 and ang(D, E)[K].max() < 2e-5


def test_shadow_edge_is_where_rays_are_lost():
    for r, th, a, Q in ((10., 1.2, .9, 0.), (2.1, 1.5, .5, 0.), (2.5, .3, .998, 0.), (50., 1., 0., .8), (6., 0.7, .5, .6), (8., 0., .9, 0.)):
        K = T.shadow_edge(r, th, a, Q, 400); c = K.mean(0); c /= np.linalg.norm(c); t = K - (K @ c)[:, None] * c; t /= np.linalg.norm(t, axis=1)[:, None]; e = 1e-5; F = T.frame(max(th, 1e-7))
        a0 = T.sky(r, th, ((K + e * t) / np.linalg.norm(K + e * t, axis=1)[:, None]) @ F, a, Q)[0]; a1 = T.sky(r, th, ((K - e * t) / np.linalg.norm(K - e * t, axis=1)[:, None]) @ F, a, Q)[0]
        assert (a0 != a1).mean() > .985


def test_rings_and_known_shadow():
    assert abs(T.shadow_static(3.0) - math.pi / 2) < 1e-7
    for r0 in (10., 100., 1000.):
        q = T.ring_angles(r0, 1e9); assert (np.diff(q) < 0).all() and q[-1] > T.shadow_static(r0)
    q = T.ring_angles(1e6, 1e6)[0]; assert abs(q / math.sqrt(4 / 2e6) - 1) < 2e-3      # thin lens: 4M D_ls/(D_l D_s)


def test_time_symmetry():
    """Photon sent back from where it came: the sweep from r0 to r1 equals the sweep from r1 to r0."""
    b = np.linspace(5.3, 9, 40); assert np.abs(T.sweep(b, 10., True, 50.) - T.sweep(b, 50., True, 10.)).max() < 1e-12


def test_plane_crossings():
    """Points on the equator found by truth.planes lie on the photon: without spin the swept angle to them is exact."""
    th = 1.3; d = ball(3000); c, H, lam, w = T.planes(20., th, d, 0.0); F = T.frame(th); n0 = F[0]
    for i in np.nonzero(c > 0)[0][:300]:
        for k in range(c[i]):
            r, ph = H[i, k]; X = np.array([math.cos(ph), math.sin(ph), 0]); t = d[i] - (d[i] @ n0) * n0; t /= np.linalg.norm(t); b = T.impact(20., math.acos(-(d[i] @ n0)))
            A = math.atan2(X @ t, X @ n0) % (2 * math.pi)
            o = [float(T.sweep(b, 20., d[i] @ n0 < 0, r))] if d[i] @ n0 < 0 and b > 27**.5 else []; z = T._roots(b); o.append(float(T._arc(b, 1 / 20., 1 / r, z)))
            assert min(abs(math.remainder(q - A, 2 * math.pi)) for q in o) < 1e-7


def test_falling_viewer():
    r0 = 5.; d = ball(4000); st, D, g = T.fall_sky(r0, d); v = math.sqrt(2 / r0)
    s, k = T.aberrate(d, [-v, 0, 0]); s2, D2, w = T.sky(r0, math.pi / 2, s)
    assert (st == s2).all() and ang(D, D2)[st == 0].max() < 1e-7
    assert np.abs(g / (w * k) - 1)[st == 0].max() < 1e-9
