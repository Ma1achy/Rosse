"""Known limits. python3 -m pytest tests -q"""
import os, sys
import numpy as np, pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import flow, decks, trace as T, light
from flow import Flow, Solver, pad, velocity, advect, invert_modes, unit, DAY
from scipy.fft import rfft, irfft

def grid(ny): dl = np.pi / ny; return dl, -np.pi / 2 + (np.arange(ny) + .5) * dl, (np.arange(2 * ny) + .5) * dl
def test_inversion_returns_a_spherical_harmonic():
    dl, la, lo = grid(256); R = 7e7; Y = (np.cos(la)**3 * np.sin(la))[:, None] * np.cos(3 * lo); k2 = np.full(256, 1 / 2e6**2); F = -(20 / R**2 + k2[0]) * Y
    p = irfft(invert_modes(rfft(F, axis=1), la, dl, k2, R), 512, axis=1); assert np.abs(p - Y).max() < 2e-3 * np.abs(Y).max()
def test_wind_does_not_pile_up():
    dl, la, lo = grid(256); g = np.random.default_rng(1); p = sum(g.normal() * np.cos(la)[:, None]**m * np.cos(m * lo + g.uniform(0, 6)) for m in range(1, 9)) * 1e8; V = velocity(pad(p), la, dl, 7e7)[2:-2, 2:-2].astype(float)
    u = -V[..., 0] * np.sin(lo) + V[..., 1] * np.cos(lo); v = V[..., 2] / np.cos(la)[:, None]; vc = v * np.cos(la)[:, None]; d = np.gradient(u, dl, axis=1) + np.gradient(vc, dl, axis=0); s = np.gradient(u, dl, axis=1); k = slice(40, -40); assert np.abs(d[k, 3:-3]).max() < .02 * np.abs(s[k, 3:-3]).max()
def test_solid_turn_carries_a_patch_over_the_pole():
    """A turn about an axis in the equator takes a blob through both polar regions and back."""
    ny = 128; dl, la, lo = grid(ny); R = 1.; X = np.stack([np.cos(la)[:, None] * np.cos(lo), np.cos(la)[:, None] * np.sin(lo), np.repeat(np.sin(la)[:, None], 2 * ny, 1)], -1); V = np.cross(np.array([1., 0, 0]), X); pv = lambda a: np.stack([pad(a[..., i]) for i in range(3)], -1).astype(np.float32); q = np.exp(-((X - unit(90, 10))**2).sum(-1) / .08); a = q.copy()
    for _ in range(64): a = advect(pad(a), pv(V), la, dl, 2 * np.pi / 64, R)
    assert np.abs(a - q).max() < .06
def small(**kw): return Flow('t', 7e7, 1.76e-4, np.array([[-90, 0], [-30, 40], [0, 90], [30, 40], [90, 0]], float), ny=96, storms=20., vortices=[[40., -30., 5e6, 1.4, 60., 0.]], **kw)
def test_jets_alone_stay_put():
    F = small(); F.storms = 0.; F.vortices = []; s = Solver(F); [s.step() for _ in range(30)]; u = -np.gradient(s.psi(), s.dl, axis=0).mean(1) / F.R; assert np.abs(u - s.u)[4:-4].max() < 1.5
def test_same_seed_same_flow_for_any_thread_count():
    import numba; out = []
    for n in (1, min(3, numba.config.NUMBA_NUM_THREADS)):
        numba.set_num_threads(n); s = Solver(small()); [s.step() for _ in range(12)]; out.append(s.q.copy())
    numba.set_num_threads(numba.config.NUMBA_NUM_THREADS); assert np.array_equal(out[0], out[1])
def test_births_of_a_day_do_not_depend_on_other_days():
    F = small(); a = flow.storm_rows(F, 0, 9 * DAY, 5); b = flow.storm_rows(F, 4 * DAY, 5 * DAY, 5); assert np.array_equal(a[(a[:, 0] >= 4 * DAY) & (a[:, 0] < 5 * DAY)], b)
@pytest.fixture(scope='module')
def weather():
    F = small(spinup=1., keep=5.); L = np.linspace(-90, 90, 19); return T.Weather(F, np.stack([L, L * 0 + .3, .5 + L / 180, L * 0 + 1.], 1), eddies=[(2e6, 8., 1.)], window=3.)
def pts(n=20000): g = np.random.default_rng(0); p = g.normal(size=(n, 3)); return p / np.linalg.norm(p, axis=1, keepdims=True)
def test_a_uniform_dye_stays_uniform(weather): o = weather(pts()); assert np.allclose(o['cloud'], .3, atol=1e-5); assert 0 <= o['dye'].min() and o['dye'].max() <= 1
def test_texture_does_not_pulse(weather):
    s = [[np.std(n) for n in weather(pts(60000), t)['n']] for t in np.linspace(weather.t0 + 3.1 * DAY, weather.t1, 7)]; s = np.array(s); assert (s.std(0) / s.mean(0)).max() < .08
def test_moves_smoothly(weather):
    p = pts(); a, b, c = (weather(p, weather.t1 - k)['n'][0] for k in (0., 600., 1200.)); assert np.abs(a - b).mean() < .15; assert np.abs(a - c).mean() > np.abs(a - b).mean()
def test_cloud_bases():
    b = {n: p for n, p, *_ in decks.bases(decks.KNOWN['jupiter'])}; assert .5 < b['NH3'] < 1. and 1.8 < b['NH4SH'] < 3. and 4.5 < b['H2O'] < 8.; b = {n: p for n, p, *_ in decks.bases(decks.KNOWN['neptune'])}; assert 1. < b['CH4'] < 2.5 and b['H2S'] > 3
def test_effective_temperatures(): assert abs(decks.KNOWN['jupiter'].Teff - 124.4) < 3 and abs(decks.KNOWN['neptune'].Teff - 59.3) < 2
def test_glare_keeps_light(): X = np.zeros((200, 200, 3)); X[100, 100] = 1e4; Y = light.glare(X); assert .9 < Y.sum() / X.sum() <= 1.0001
