import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np, field as F, wind as W, light as L

def test_dipole_limit():
    g = np.zeros((2, 2)); h = g.copy(); g[1, 0] = -3e4; e = F.b_at(1., 0., 0., g, h, F.NOCR, F.NOIMG); p = F.b_at(0., 0., 1., g, h, F.NOCR, F.NOIMG)
    assert np.allclose(e, (0, 0, 3e4)) and np.allclose(p, (0, 0, -6e4))
def test_no_monopole_no_curl():
    g, h = F.PRESETS['uranus']; x = np.array([.7, -.9, .8]); e = 1e-4; J = np.array([(np.array(F.b_at(*(x + e*d), g, h, F.NOCR, F.NOIMG)) - F.b_at(*(x - e*d), g, h, F.NOCR, F.NOIMG)) / 2 / e for d in np.eye(3)])
    assert abs(np.trace(J)) < 1e-5 * np.abs(J).max() and np.abs(J - J.T).max() < 1e-5 * np.abs(J).max()
def test_harmonics_against_potential():
    """n = 2, m = 1 and n = 3, m = 3 against derivatives of Schmidt functions written out."""
    def V(x, n, m):
        r = np.linalg.norm(x); c = x[2] / r; s = (1 - c*c)**.5; ph = np.arctan2(x[1], x[0]); P = {(2, 1): 3**.5 * c * s, (3, 3): (5/8)**.5 * s**3}[(n, m)]; return P * np.cos(m * ph) / r**(n + 1)
    x = np.array([.5, .6, .9]); e = 1e-5
    for n, m in ((2, 1), (3, 3)):
        g = np.zeros((4, 4)); g[n, m] = 1; grad = -np.array([(V(x + e*d, n, m) - V(x - e*d, n, m)) / 2 / e for d in np.eye(3)]); assert np.allclose(F.b_at(*x, g, 0*g, F.NOCR, F.NOIMG), grad, rtol=1e-5, atol=1e-7)
def test_line_is_dipole_line():
    g = np.zeros((2, 2)); g[1, 0] = -3e4; c = np.radians(20.); p = np.array([np.sin(c), 0, np.cos(c)]); L_ = F.line(p, g, 0*g); r = np.linalg.norm(L_, axis=1); s2 = (L_[:, 0]**2 + L_[:, 1]**2) / r**2
    k = r > 1.01; assert np.allclose(r[k] / s2[k], 1 / np.sin(c)**2, rtol=.004) and abs(L_[-1, 2] + np.cos(c)) < .02
def test_presets_tilt_offset():
    want = dict(earth=9.2, jupiter=10.3, saturn=0, uranus=58.6, neptune=46.9, ganymede=4.3, mercury=0)
    for k, v in want.items(): assert abs(F.tilt(*F.PRESETS[k]) - v) < .3, (k, F.tilt(*F.PRESETS[k]))
    assert .28 < np.linalg.norm(F.offset(*F.PRESETS['uranus'])) < .38 and .45 < np.linalg.norm(F.offset(*F.PRESETS['neptune'])) < .6 and abs(F.offset(*F.PRESETS['mercury'])[2] - .196) < .02
RECS = dict(earth=(dict(kind='rock', radius=6.371e6, mass=5.97e24, core=.546, core_flux=.03, spin=86164., seed=1), 30300), jupiter=(dict(kind='giant', radius=7.149e7, mass=1.898e27, luminosity=3.35e17, spin=35730., seed=1), 4.28e5),
            mercury=(dict(kind='rock', radius=2.44e6, mass=3.3e23, core=.5, core_density=7.5e3, core_flux=.003, lid=.45, spin=5.07e6, seed=1), 190.), venus=(dict(kind='rock', radius=6.05e6, mass=4.87e24, core=.53, core_flux=0., spin=2.1e7, seed=1), 0.),
            saturn=(dict(kind='giant', radius=6.03e7, mass=5.68e26, luminosity=8.6e16, core=.6, lid=.1, spin=38362., seed=1), 21200.), neptune=(dict(kind='ice', radius=2.48e7, mass=1.02e26, luminosity=3.3e15, spin=58000., seed=1), 14200.))
def test_scaling_lands_within_three():
    for k, (r, want) in RECS.items():
        got = np.linalg.norm(F.dipole(*F.seeded_gauss(r)))
        assert (got == 0 if want == 0 else want / 3 < got < want * 3), (k, got, want)
def test_magnetopause():
    w = dict(pdyn=2.); assert abs(W.magnetopause(30000, w) - 10.2) < .5; assert W.magnetopause(190., dict(pdyn=14.)) < 1.7; assert W.magnetopause(0, w) == 0
def test_storm_pushes_oval():
    a = [W.oval(10.2, k)[1] for k in range(10)]; assert all(np.diff(a) > 0) and abs(a[2] - (90 - 65.2 + 1.04*2)) < 3 and abs(a[8] - (90 - 65.2 + 8.3)) < 4
def test_earth_power(): 
    w = dict(v=400., n=5., B=5., clock=np.pi/2); assert 5e9 < W.power(1., 10., 6.371e6, 3e4, w) < 1e11
def test_io_power():
    p = W.io_power(4.17e-4, 7.149e7, 5.9, 1.82e6, 35730., 152850.); assert 1e11 < p < 5e12
def test_wind_repeats(): s = dict(seed=4, cme=2.); assert W.star_wind(s, 1., 12345.) == W.star_wind(s, 1., 12345.)
def test_energy_closes():
    air, T = L.earth_air()
    for E in (.5, 2., 10., 30.): q = L.ionise(E, air, T, raw=True); assert abs(np.trapezoid(q, L.Z * 1e5) / 1e6 * .035 / 6.2415e8 - 1) < .09, E
def test_heights():
    air, T = L.earth_air(); pk = [L.Z[np.argmax(L.ionise(E, air, T))] for E in (1., 5., 10., 30.)]; assert all(np.diff(pk) < 0) and 140 < pk[0] < 190 and 100 < pk[2] < 113 and pk[3] < 98
    P, _ = L.profile_table([5.]); g = L.Z[np.argmax(P[0, 0])]; r = L.Z[np.argmax(P[0, 1])]; assert 105 < g < 125 and 200 < r < 280
def test_brightness():
    P, _ = L.profile_table([4., 15.]); R = L.rayleighs(P); assert 600 < R[0, 0] < 3000 and 120 < R[0, 2] < 300 and R[0, 1] < R[0, 0]
    P, _ = L.profile_table([8., 30.]); R = L.rayleighs(P); assert R[1, 0] / R[1, 2] < .85 * R[0, 0] / R[0, 2]          # quenched low down: the foot turns violet and pink
def test_ibc(): 
    c = L.line_colours([.5577])[0]; assert .015 < c[1] * 100 < .025                                 # IBC III green is about 0.02 cd/m^2
def test_camera_white():
    c = L.star_colours(4000.)[0]; assert np.allclose(c[4:], L.MIX.sum(1), rtol=.01)
def test_air_loss():
    m = W.air_loss(6.42e23, 3.39e6, 0., dict(n=2.8, v=400.))[0]; e = W.air_loss(5.97e24, 6.371e6, 10., dict(n=6., v=400.))[0]; assert 1 < m < 4 and .5 < e < 4
