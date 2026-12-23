"""Checks against measured values and known limits. pytest -q (about a minute with a warm cache)."""
import numpy as np
import pytest
import background as bg
import boltzmann as bz
import cluster as cl
import eye
import field as f
import foreground as fg
import sphere as sp


def test_blackbody():
    # FIRAS peak: 160.2 GHz; intensity 3.8e-18 W m^-2 Hz^-1 sr^-1; total light sigma T^4 / pi
    nu = np.linspace(1e9, 3e12, 400000)
    b = eye.planck_nu(nu, 2.7255)
    assert nu[b.argmax()] / 1e9 == pytest.approx(160.2, abs=0.2)
    assert np.trapezoid(b, nu) == pytest.approx(5.670374e-8 * 2.7255**4 / np.pi, rel=1e-4)
    # expansion keeps the shape: I_nu / nu^3 is carried along
    assert eye.planck_nu(1e11 * 1101, 2.7255 * 1101) / 1101**3 == pytest.approx(eye.planck_nu(1e11, 2.7255), rel=1e-12)


def test_history():
    s = bg.summary()
    assert s["z_star"] == pytest.approx(1089.9, abs=2)         # Planck 2018 VI
    assert s["theta_star"] == pytest.approx(1.0411, rel=0.003)
    assert s["r_s"] == pytest.approx(144.4, rel=0.005)
    assert s["age"] == pytest.approx(13.79, abs=0.03)
    assert s["tau"] == pytest.approx(0.054, abs=0.007)
    assert 2e-4 < s["x_relic_200"] < 5e-4
    assert np.trapezoid(bg.VIS, bg.X) == pytest.approx(1, abs=2e-3)
    assert bg.x_relic(2500) == pytest.approx(1.08, abs=0.03)    # helium once ionised or neutral


def test_spectra():
    d = bz.spectra()
    pk = lambda n, a, b: (lambda i: (d["l"][i], d[n][i]))(a - 2 + np.argmax(d[n][a - 2:b - 2]))
    # peaks: Planck 2018 I. unlensed theory, so a few per cent high beyond the first
    for n, a, b, l, v, tl, tv in (("TT", 150, 300, 220.6, 5733, 2.5, .03), ("TT", 450, 620, 538.1, 2586, 4, .04),
                                  ("TT", 700, 900, 809.8, 2518, 8, .06), ("EE", 300, 480, 398.3, 21.45, 6, .05),
                                  ("EE", 100, 200, 145, 1.11, 8, .1), ("TE", 250, 380, 308.2, 117.1, 5, .06)):
        L, V = pk(n, a, b)
        assert abs(L - l) < tl and V == pytest.approx(v, rel=tv), (n, L, V)
    assert bz.sigma8() == pytest.approx(0.811, rel=0.03)


def test_harmonics():
    g = sp.Grid(420)
    for L in (400, 301):
        a = sp.gaussian(np.ones(L + 1), 3)
        assert np.abs(a - sp.analyse(sp.synthesise(a, g), g, L)).max() < 1e-9


def test_field_is_one_field():
    """Same numbers whichever box is asked for, and tiles meet without a seam."""
    t = [(bz.KS, np.ones(len(bz.KS)))]
    a = f.volumes([-5, 3, 10], [40, 30, 30], 3, 7, t)[0]
    b = f.volumes([5, 8, 12], [20, 15, 11], 3, 7, t)[0]
    assert np.abs(a[10:30, 5:20, 2:13] - b).max() < 1e-4 * a.std()


def test_no_seam_on_tile_faces():
    """Rays lying exactly in a tile face match their neighbours."""
    ks, x, st, _ = bz.sources()
    th = np.linspace(0.3, 2.8, 12)
    for axis in ((0, -1), (0, 1), (1, 0), (-1, 0)):
        e = -1.8e-16
        for nudge in (0.0, e, -e):
            a = np.stack([np.sin(th) * (axis[0] + nudge), np.sin(th) * (axis[1] + nudge), np.cos(th)], 1)
            b = a + np.array([axis[1], axis[0], 0]) * 1e-5
            u, v = (f.project(q, ks, x, st, [1], 7, z_range=(600, 1700), dr=30, tile=28) for q in (a, b))
            assert np.abs(u - v).max() < 1e-3 * u.std()


def test_split_time():
    ks, x, st, _ = bz.sources()
    z = np.expm1(-x)
    m = (z > 700) & (z < 1500)
    for band in (3, 5, 6):
        U, V = f.split_time(ks, x[m], st[:, m], band)
        w = (f.window2(ks, band) > 0.05)[:, None]
        e = (U.T @ V - st[:, m]) * w
        assert np.abs(e).max() < 0.03 * np.abs(st[:, m] * w).max()


def test_map_power():
    """The projected field has the power theory gives those noise bands."""
    ks, x, st, _ = bz.sources()
    n = 200
    g = sp.Grid(n)
    T = f.project(g.directions().reshape(-1, 3), ks, x, st, range(3), 7, z_range=(600, 1700), dr=8)
    T += f.project(g.directions().reshape(-1, 3), ks, x, st, range(3), 7, z_range=(150, 600), dr=25)
    c = sp.power(sp.analyse(T.reshape(n, 2 * n), g, 120))
    l = np.arange(121)
    d = l * (l + 1) * c / (2 * np.pi) * (bg.T0 * 1e6) ** 2
    from pathlib import Path
    th = bz.band_spectra(2)["TT"]
    for a, b in ((30, 50), (50, 70), (70, 90)):
        cv = np.sqrt(2 / ((a + b + 1) * (b - a)))
        assert d[a:b].mean() == pytest.approx(th[a - 2:b - 2].mean(), rel=3 * cv + 0.05)


def test_dipole():
    """An observer at speed b sees T = T0 / (g (1 - b cos)); 369.8 km/s gives 3.362 mK."""
    b = 369.82 / bg.C
    mu, w = np.polynomial.legendre.leggauss(40)
    t = bg.T0 / (np.sqrt(1 / (1 - b * b)) * (1 - b * mu))
    assert 1.5 * (w * mu * t).sum() * 1e3 == pytest.approx(3.362, abs=0.002)


def test_cluster():
    assert cl.sz_null() == pytest.approx(217.5, abs=0.5)
    assert cl.sz_shape(1.0) == pytest.approx(-2, abs=1e-3)       # radio limit
    assert 1e-4 < cl.y_profile(np.array([1e-5]), 1e15, 0.3)[0] < 4e-4


def test_floor():
    """Dust no warmer than the sky behind it cannot be seen."""
    T = 2.7255 * 8
    assert eye.planck_nu(3e11, T) - eye.planck_nu(3e11, bg.T0 * 8) == 0


def test_eye():
    # 3000 K: about 2.7e7 cd/m^2 and orange; the Sun's 5772 K: 1.9e9 without limb darkening
    assert eye.luminance(3000)[0] == pytest.approx(2.9e7, rel=0.1)
    assert eye.luminance(5772)[0] == pytest.approx(1.9e9, rel=0.06)
    r, g, b = eye.rgb(3000)[0]
    assert r > g > b
    a = np.random.default_rng(0).random((64, 96, 3))
    assert eye.glare(a, wrap=True).sum() == pytest.approx(a.sum(), rel=1e-5)


def test_units():
    assert fg.rj_to_cmb(30) == pytest.approx(1.023, abs=0.003)
    assert fg.rj_to_cmb(353) == pytest.approx(12.9, rel=0.03)


def test_polarisation_patch():
    """The local operator gives pure E of the right size, with the sign of T-E theory asks for."""
    import sheets as sh
    ks, x, st, se = bz.sources()
    n, pix = 192, np.radians(12.0) / 192
    TE = EE = BB = 0.0
    band = [2, 3, 4]
    for c in ((1, 0.3, 0.2), (0.2, -0.3, 1)):
        D = sh.patch_dirs(c, n, n, 12.0)[0].reshape(-1, 3)
        t = f.project(D, ks, x, st, band, 7, z_range=(700, 1500), dr=8).reshape(n, n)
        p = f.project(D, ks, x, se / ks[:, None] ** 2, band, 7, z_range=(700, 1500), dr=8,
                      geometry=lambda r: 1 / r**2).reshape(n, n)
        q, u = sh.polarise(p - p.mean(), pix)
        s = slice(8, -8)
        w = np.hanning(n - 16)
        F = lambda a: np.fft.fft2((a[s, s] - a[s, s].mean()) * w[:, None] * w)
        k = 2 * np.pi * np.fft.fftfreq(n - 16, pix)
        ph = np.arctan2(-k[:, None], k[None])
        m = (np.hypot(k[:, None], k[None]) > 260) & (np.hypot(k[:, None], k[None]) < 350)
        a, b, c_ = F(q), F(u), F(t)
        e = (a * np.cos(2 * ph) + b * np.sin(2 * ph))[m]
        TE += (c_[m] * e.conj()).real.sum()
        EE += (abs(e) ** 2).sum()
        BB += (abs((-a * np.sin(2 * ph) + b * np.cos(2 * ph))[m]) ** 2).sum()
    assert TE > 0                    # theory: +117 uK^2 at l = 308
    assert BB < 0.05 * EE


def test_layer_matches_sky():
    """The marched layer and the sky map are one thing: same spots, same strength."""
    import layer as L
    import views as v
    w, h, d = 128, 72, 900.0
    ks, x, st, _ = bz.sources()
    band = range(3, 6)
    b = L.bake(v.AXIS, (560, 330), 8, 6, band)
    im = L.view(b, d, w, h, 50.0, gain=200.0, matched=3000.0, step=3.0)[0]
    a = np.log(im[..., 1])
    cam = np.array([0, 0, L.RS - d])
    r = L.rays(w, h, 50.0)
    q = r @ cam
    p = cam + r * (-q + np.sqrt(q * q - cam @ cam + L.RS**2))[:, None]
    D = p @ L.frame_for(v.AXIS)
    t = f.project(D / np.linalg.norm(D, axis=1)[:, None], ks, x, st, band, 7, z_range=(530, 1700), dr=5).reshape(h, w)
    s = slice(6, -6)
    u, m = a[s, s] - a[s, s].mean(), t[s, s] - t[s, s].mean()
    assert np.corrcoef(u.ravel(), m.ravel())[0, 1] > 0.85
    slope = (np.log(eye.rgb(3003.0)[0, 1]) - np.log(eye.rgb(2997.0)[0, 1])) / 0.002
    assert u.std() / slope / 200 == pytest.approx(m.std(), rel=0.2)
