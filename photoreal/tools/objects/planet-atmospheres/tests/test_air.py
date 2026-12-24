"""Known limits for the planet-air reference. Quick set: pytest tests -q (about a minute)."""
import os, sys
import numpy as np, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import optics as O, worlds as W, truth, cheap, refract as F, weather as M, aurora as A, clouds as C, giant, earthlike as EL
from optics import _mie, MU, THETA, LAM

# --- optics
def test_mie_published_cases():                       # Bohren & Huffman's sample case and two standard ones
    assert abs(_mie(5.21282, complex(1.55, 0), MU)[0] - 3.10543) < 1e-4
    q = _mie(1000., complex(1.5, .1), MU); assert abs(q[0] - 2.0197) < 1e-4 and abs(q[1] - 1.1069) < 1e-4 and abs(q[2] - .9508) < 1e-4
def test_phase_functions_are_normalised():
    for P in (O.rayleigh_phase(MU), O.mie(.55, 1.5, .3, 1.5, .004)[3], C.droplet_phase()): assert abs(np.trapezoid(P, MU) / -2 - 1) < 2e-3
def test_sun_is_133_klx():
    f = np.linspace(.36, .78, 400); assert abs(683 * np.trapezoid(O.sun_irradiance(f) * O.cie(f)[:, 1], f) - 133e3) < 3e3
def test_ten_wavelengths_carry_the_colour():
    f = np.linspace(.36, .78, 421); s = lambda l: O.sun_irradiance(l) * l**-4; assert np.abs(O.chroma(s(LAM)) - O.chroma(s(f), f)).max() < .004
def test_air_column():                                # sea-level Rayleigh depth 0.097 at 0.55 um
    L = W.layers(W.earth(), .55); assert abs((L.sca[0] * np.diff(L.r)).sum() - .0973) < .002

# --- Monte Carlo against closed results
def slab(ph, tau=60., A=0., w=1.):
    n = 60; e = np.full(n, tau / 1000.); return W.Layers(np.linspace(1e9, 1e9 + 1000., n + 1), (w * e)[None], e, ph[None], np.zeros(1), A, 1.)
def test_lambert_disc(): L = slab(np.ones(THETA.size), 1e-6, 1.); assert abs(truth.phase_curve(None, .5, n=4000, spp=2, L=L)[0] - 2 / 3) < 2e-3
def test_isotropic_half_space():                      # geometric albedo = integral of mu H^2 / 4, by Chandrasekhar's H, albedo 0.9
    w = .9; x, q = np.polynomial.legendre.leggauss(64); x = (x + 1) / 2; q = q / 2; H = np.ones(64)
    for _ in range(300): H = 1 / (np.sqrt(1 - w) + w / 2 * np.sum(q * x * H / (x[:, None] + x), 1))
    assert abs(truth.phase_curve(None, .5, n=20000, spp=8, L=slab(np.ones(THETA.size), w=w))[0] / (w / 4 * np.sum(q * x * H * H)) - 1) < .01
def test_no_loss_no_gain(): assert abs(truth.spherical_albedo(None, .5, n=4000, spp=2, L=slab(O.rayleigh_phase(MU), 3., 1.)) - 1) < 5e-3

# --- the cheap sky
@pytest.mark.parametrize('name,lam,limit', [('earth', .55, .05), ('titan', .55, .08), ('jupiter', .55, .08)])
def test_moments_match_truth(name, lam, limit):
    w = W.ALL[name](); L = W.layers(w, lam); m = cheap.Sky(w, lam); o = np.array([0, 0, w.radius + 2.]); s = np.array([.5, 0, .866]); d = np.array([[-.3, .1, .949], [-.7, .2, .686], [0, .8, .6], [-.6, -.6, .529]])
    T, _ = truth.radiance(w, lam, o, d, s, 6000, L=L); assert abs(m.radiance(o, d, s)[0].mean() / T.mean() - 1) < limit
    assert abs(cheap.phase_curve(m) / truth.phase_curve(w, lam, n=2500, spp=20, L=L)[0] - 1) < limit
def test_energy_at_the_ground():                      # clear-day light at 60 degrees: direct plus diffuse under the star's own
    m = cheap.Sky(W.earth(), .55); a, b = m.irradiance(np.sin(np.radians(60))); assert .8 < (a + b) / (m.E * np.sin(np.radians(60))) < 1.

# --- refraction
def test_refraction_table():                          # 34, 9.9, 5.3, 0.97 arcmin; ours has 288 K at the ground
    assert np.allclose(F.refraction_table(W.earth()), [33.9, 9.8, 5.3, .96], rtol=.025)
def test_eclipse_height():                            # rays need 0.69 degrees of bend to put the Sun's edge on the Moon: a few km up
    b = F.Bend(W.earth(), .55); z = np.linspace(500, 2e4, 40); D = np.degrees(b.limb(6.371e6 + z)[0]); ok = np.isfinite(D); assert 2e3 < np.interp(-.68, -D[ok], z[ok]) < 9e3

# --- weather
def test_generations():
    for t in np.linspace(0, 9e5, 37):
        g = M.generations(t, 1e5); assert abs(sum(q[2]**2 for q in g) - 1) < 1e-12 and all(0 <= q[1] <= 1e5 for q in g)
def test_reborn_with_new_seed(): assert len({q[0] for t in np.arange(0, 1e7, 5e4) for q in M.generations(t, 1e5)}) > 190
def _jup(P, t):
    V, D = giant.ovals(giant.jet_table(giant.JUP), 7e7, 5, t); return V, D
def test_wind_has_no_sources():                       # divergence against gradient, on the sphere
    P = np.random.default_rng(1).normal(size=(40, 3)); P /= np.linalg.norm(P, axis=1, keepdims=True); jet = giant.jet_table(giant.JUP); V, _ = _jup(P, 0.); ed = np.array([[7.7, 16., 1e6, 0.], [18., 15., 5e5, 0.]]); h = 1e-4; r = []
    w = lambda p: np.array(M.wind(*(p / np.linalg.norm(p)), 1e5, 7e7, jet, V, ed, np.zeros(5), 5)) / np.linalg.norm(p)
    for p in P:
        if abs(p[2]) > .97: continue
        J = np.array([(w(p + h * e) - w(p - h * e)) / (2 * h) for e in np.eye(3)]); r.append((abs(np.trace(J)), np.abs(J).max()))
    r = np.array(r); assert np.median(r[:, 0] / r[:, 1]) < 5e-3
def test_solid_turn_is_exact():                       # a jet of constant angular speed only moves longitude
    lat = np.linspace(-np.pi / 2, np.pi / 2, 721); jet = np.stack([lat, 100 * np.cos(lat), 0 * lat], -1); p = M.unit(10., 40.)[None]; X = M.trace(p, 0., np.array([1e5]), 2e3, 7e7, jet, np.zeros((1, 7)), np.zeros((1, 4)), np.zeros((0, 4)), np.zeros(5), 1)[0, 0]
    assert abs(np.degrees(np.arctan2(X[1], X[0])) - (10 - np.degrees(100 * 1e5 / 7e7))) < 2e-3 and abs(np.degrees(np.arcsin(X[2])) - 40) < 2e-3
def test_weather_is_a_function_of_time_and_steady():
    P, _, La = M.lonlat_grid(96, 48); w = np.cos(La).ravel(); a = EL.weather(P, 30 * M.DAY, 11, 300)[0]; b = EL.weather(P, 30 * M.DAY, 11, 300)[0]; assert np.array_equal(a, b)
    c = [np.average(EL.weather(P, d * M.DAY, 11, 300)[0][:, 0] > 1, weights=w) for d in (30, 30.4, 31, 47, 200, 3000)]; assert np.std(c) < .05 and .3 < np.mean(c) < .75
    n = EL.weather(P, 30 * M.DAY + 600, 11, 300)[0]; f = lambda x: 1 - np.exp(-.1 * x[:, 0]); assert np.abs(f(n) - f(a)).mean() < .25 * np.abs(f(EL.weather(P, 60 * M.DAY, 11, 300)[0]) - f(a)).mean()
def test_hadley_width(): assert 25 < np.degrees(M.hadley_edge(6.371e6, 7.292e-5)) < 40

# --- clouds
def test_slab_flux():                                 # path-traced plane albedo of loss-free cloud (fit_clouds.py geometry; sums to 1.00 with the light passed)
    mu, q = np.polynomial.legendre.leggauss(8); mu = (mu + 1) / 2; q = q / 2; ph = (np.arange(8) + .5) * np.pi / 8
    for tau, m0, up in ((10, .7, .503), (40, .95, .755), (40, .7, .796), (40, .35, .860)): R = sum(2 * m * w * np.mean([C.slab(tau, m0, m, p, True) for p in ph]) for m, w in zip(mu, q)); assert abs(R / up - 1) < .12
def test_uniform_volume_depth():
    v = C.Volume(np.full((16, 16, 20), .002, np.float32), 100., 100., periodic=True); T = v.light(np.array([0, 0, 1.])); assert abs(T[8, 8, 0] - .002 * 1950) < .3
# --- aurora
def test_rayleigh_unit(): assert abs(A.rayleighs_to_radiance(1., .5577) - 2.835e-7) < 2e-9
def test_flash_rate(): assert abs(A.flash_rate(15.) - 3.44e-5 * np.exp(4.9 * np.log(15))) < 1e-9 and 19.9 < A.flash_rate(15.) < 20
