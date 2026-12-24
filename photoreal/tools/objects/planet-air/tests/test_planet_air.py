"""Light solver, bands, phase tables and camera against known limits. Needs `cargo build --release` first. python3 -m pytest -q tests"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, pytest
import air, develop as D, check as C, green as G
from air import O, LAM
@pytest.fixture(scope='module')
def rec():
    os.makedirs(C.HERE + '/out', exist_ok=True)
    for n in ('earth', 'ozone_free', 'mars'): air.export(air.RECORDS[n](), f'{C.HERE}/out/{n}.air')
def test_agrees_with_monte_carlo(rec):
    v = [(60, 90), (20, 180), (10, 40)]; T, e = C.reference('earth', [25.], [3, 9], views=v, noise=.008, budget=6.); P, _ = C.probe('earth', [(2, *q, 25.) for q in v], ['bend=0']); assert np.all(abs(P[:, [3, 9]] / T[0] - 1) < .05 + 3 * e[0] / T[0])
def test_twilight_blue_needs_ozone(rec):
    """Hulburt, and Lange et al. 2023: without ozone the zenith at sunset turns yellowish-grey."""
    a, b = (O.chroma(C.probe(n, [(2, 90, 0, -3.)])[0], LAM)[0] for n in ('earth', 'ozone_free')); assert a[0] < .27 and b[0] > a[0] + .03
def test_twilight_fades_and_pink_stands_over_shadow(rec):
    P = O.to_xyz(C.probe('earth', [(2, 90, 0, s) for s in (0, -3, -6, -9, -12)])[0], LAM)[:, 1]; assert np.all(P[1:] < P[:-1] * .35); assert .1 < P[2] < 5
    X = O.chroma(C.probe('earth', [(2, e, 180, -2.) for e in (.5, 4., 9., 40.)])[0], LAM)[:, 0]; assert max(X[1:3]) > X[0] and max(X[1:3]) > X[3] + .03
def test_mars_glow_is_blue_near_the_sun_only(rec):
    P = C.probe('mars', [(2, 4, a, 4.) for a in (3., 40.)])[0]; r = P[:, 3] / P[:, 12] / (O.sun_irradiance(LAM[3]) / O.sun_irradiance(LAM[12])); assert r[0] > 2 * r[1]
def test_bending_matches_the_textbook(rec):
    """34, 9.9 and 5.3 arc minutes at 0, 5 and 10 degrees (PRIOR)."""
    import subprocess; r = subprocess.run([C.BIN, 'bend', f'air={C.HERE}/out/earth.air', 'el=0,5,10'], capture_output=True, text=True).stdout.split(); b = np.array(r[::2], float); assert np.allclose(b, [34., 9.9, 5.3], rtol=.06), b
def test_glare_keeps_light_and_balance_makes_white():
    L = np.zeros((64, 64, 3)); L[32, 32] = 1.; assert abs(D.spread(L, .05, .04)[..., 0].sum() - 1) < .02
    for T in (3000, 5500): w = np.linalg.inv(D.M) @ D.planckian(T); x = D.balance(T) @ w; assert np.ptp(x / x.mean()) < .02
def test_colours_keep_hue_when_pulled_in():
    x = D.gamut(np.array([[1., .5, -.3]])); assert x.min() >= 0 and abs(x @ D.Y - np.array([1., .5, -.3]) @ D.Y) < 1e-9
