"""The generator, interiors and orbits. About 40 s: python -m pytest test_system.py"""
import math, random
import numpy as np
import pytest
from core import *
import interior, orbits, system as sy
import population as pop


# ---- numbers
def test_hash_is_uniform_and_addressed():
    r = Rand(0x123456789ABCDEF)
    u = np.array([r.u(s, i, d) for s in range(1, 9) for i in range(500) for d in range(8)])
    c = np.histogram(u, 32, (0, 1))[0]; chi = ((c - 1000)**2 / 1000).sum(); assert chi < 62   # 31 degrees, 0.1 %
    v = u.reshape(-1, 8); assert np.abs(np.corrcoef(v.T) - np.eye(8)).max() < 0.06
    assert r.u(3, 7, 5) == Rand(0x123456789ABCDEF).u(3, 7, 5) != Rand(0x123456789ABCDEE).u(3, 7, 5)


def test_hash_known_words():
    """A fixed answer for the WGSL version to reproduce."""
    assert pcg4(1, 2, 3, 4) == (908250390, 4044648920, 3775961919, 45698095)


def test_normal():
    from scipy.special import ndtri
    p = np.concatenate([np.geomspace(1e-9, 0.5, 200), 1 - np.geomspace(1e-9, 0.5, 200)])
    assert max(abs(normal(float(x)) - ndtri(x)) for x in p) < 2e-7


# ---- interiors
@pytest.mark.parametrize('m,fe,w,r', [(.0553, .70, 0, .383), (.815, .31, 0, .950), (1, .325, 0, 1), (.0123, .02, 0, .2727), (.1074, .24, 0, .532),
                                       (.01496, .15, 0, .286), (.0248, .15, .46, .413), (.0225, .12, .45, .404)])
def test_solid_radii_of_the_solar_system(m, fe, w, r): assert abs(interior.core_radius(m, fe, w) / r - 1) < 0.045


@pytest.mark.parametrize('m,fe,w,env,f,t,r', [(317.8, .2, .4, .91, .037, 110, 10.97), (95.16, .2, .4, .76, .011, 81, 9.14), (14.54, .1, .6, .13, .0027, 58, 3.98),
                                               (17.15, .1, .6, .10, .0011, 46, 3.865)])
def test_giant_radii(m, fe, w, env, f, t, r): assert abs(interior.radius(m, fe, w, env, f, 4570, t) / r - 1) < 0.08


# ---- orbits
def test_kepler_solver():
    e, m = np.meshgrid(np.linspace(0, 0.97, 98), np.linspace(-math.pi, math.pi, 401)); E = orbits.kepler(m, e)
    d = E - e * np.sin(E) - m; assert np.abs(d - 2 * math.pi * np.round(d / 2 / math.pi)).max() < 5e-14


def test_phase_is_exact_over_ten_billion_years():
    P = 3.5 * DAY; w = orbits.rate_word(P); t = int(1e10 * YEAR / orbits.TICK)
    a = orbits.phase(12345, w, t); assert orbits.phase(12345, w, t + 1) != a
    # One day later is one day of phase, although 1e12 turns have passed.
    d = (orbits.phase(12345, w, t + int(DAY / orbits.TICK)) - a) % 1.0; assert abs(d - 1 / 3.5) < 1e-12
    assert abs(orbits.word_period(w) / P - 1) < 1e-10
    assert orbits.phase(12345, w, -t) == orbits.phase(12345, w, -t)


def test_position_obeys_the_force_law():
    a, e, i, O, w = 1.3, 0.4, 0.3, 1.0, 2.0; n = 2 * math.pi / a**1.5; h = 1e-3
    f = lambda t: orbits.position(a, e, i, O, w, np.float64(n * t)); x = f(0.7)
    acc = (f(0.7 + h) - 2 * x + f(0.7 - h)) / h**2
    assert np.allclose(acc, -4 * math.pi**2 * x / np.linalg.norm(x)**3, rtol=2e-4)


def test_transit_time_and_depth():
    a, e, O, w = 0.05, 0.2, 0.0, 1.1; inc = math.radians(90); to = np.array([1.0, 0, 0]); word = orbits.rate_word(4 * DAY)
    t = orbits.next_conjunction(a, e, inc, O, w, 777 << 50, word, 10**15, to)
    x = orbits.position(a, e, inc, O, w, 2 * math.pi * orbits.phase(777 << 50, word, t)); d = math.hypot(x[1], x[2])
    assert x[0] > 0 and d < 1e-6 and 10**15 <= t < 10**15 + 4 * DAY / orbits.TICK
    assert abs(orbits.covered(0.0, 1.0, 0.1, 0, 0) - 0.01) < 1e-10
    assert abs(orbits.covered(0.95, 1.0, 0.1, 0, 0) - orbits.disc_overlap(0.95, 1, 0.1) / math.pi) < 1e-7
    assert abs(orbits.covered(0.5, 1.0, 1.7) - 1) < 1e-7                      # total eclipse


def test_shadow_cone():
    s, e = np.array([0, 0, 0.]), np.array([1.0, 0, 0]); rs, re = 0.00465, 4.26e-5
    assert orbits.sun_visible(e + [0.002, 0, 0], s, rs, e, re) == 0           # inside Earth's umbra, 0.0092 au long
    v = orbits.sun_visible(e + [0.02, 0, 0], s, rs, e, re); assert 0.6 < v < 1  # beyond it: annular
    assert orbits.sun_visible(e + [0.002, 0.01, 0], s, rs, e, re) == 1


def test_secular_theory_conserves_and_matches_nbody():
    import nbody
    A = dict(a=[5.2, 9.55], e=[.048, .054], inc=[.02, .03], node=[1, 2], peri=[.3, 4]); m = [9.5e-4, 2.9e-4]
    S = orbits.Secular(1.0, m, *[np.array(A[k]) for k in ('a', 'e', 'inc', 'node', 'peri')])
    assert np.allclose(S.at(0)[0], A['e'], atol=1e-12) and np.allclose(S.at(0)[1], A['inc'], atol=1e-12)
    M, X, V = nbody.start(1.0, m, *A.values(), [0, 2]); t, o = nbody.integrate(1.0, M, X, V, 0.4, 250000, 250, np.zeros((2, 2)))
    e = nbody.elements(1.0, o[..., :3], o[..., 3:], M)[1]; s = np.array([S.at(k * 100.0)[0] for k in range(len(e))])
    assert t == -1 and np.abs(e.max(0) - s.max(0)).max() < 0.010 and np.abs(e.mean(0) - s.mean(0)).max() < 0.006


# ---- systems
def test_any_age_in_any_order():
    ages = [0.1, 1, 10, 100, 5000]; ref = {a: repr(sy.generate(1.0, 0.1, a, 42)) for a in ages}
    random.Random(1).shuffle(ages); assert all(repr(sy.generate(1.0, 0.1, a, 42)) == ref[a] for a in ages)


def test_records_are_sane():
    for k in range(400):
        m = 0.1 + 1.9 * (k % 40) / 40; age = 10**(-1 + 4.6 * (k % 17) / 16)
        s = sy.generate(m, -0.5 + (k % 11) / 10, min(age, 9e3 * m**-2.5), k)
        for p in s.planets:
            assert abs(p.iron + p.rock + p.water + p.gas - 1) < 1e-6 and 0.03 < p.density < 25, p
            assert 0 <= p.e < 1 and p.a > 0 and p.t_eq > 0 and p.radius > 0 and 0 <= p.bond < 1
            for q in p.moons: assert q.a < 0.41 * p.hill * AU / 1000 and q.a > p.radius * REARTH / 1000 and q.mass < 0.35 * p.mass
        solid = sum(p.mass * (1 - p.gas) for p in s.planets) + s.disc.dust
        assert solid <= 1.05 * s.birth_dust, (k, solid, s.birth_dust)          # the child never outweighs what it was given


def test_time_order_of_events():
    s = [sy.generate(1.0, 0.0, a, 1003) for a in (0.1, 1, 10, 100, 5000)]
    assert s[0].disc.envelope > 0.4 and s[1].disc.envelope < 0.01 and s[2].disc.phase in ('II', 'none')
    assert [x.star_mass for x in s] == sorted(x.star_mass for x in s)
    n = [np.mean([len(sy.generate(1.0, 0.0, a, 500 + k).planets) for k in range(80)]) for a in (12, 4500)]
    assert n[0] > n[1]                                                         # embryos merge
    # Planets drift in smoothly: halving the time step halves the largest move, so there is no jump.
    def largest(k, n):
        prev, big = {}, 0
        for a in np.geomspace(0.5, 300, n):
            now = {p.index: p.a for p in sy.generate(1.0, 0.0, float(a), 900 + k).planets if p.index < 64}
            big = max([big] + [abs(math.log(now[i] / prev[i])) for i in now.keys() & prev.keys()]); prev = now
        return big
    for k in range(12):
        a, b = largest(k, 300), largest(k, 1200); assert b < 0.35 * a + 0.002, (k, a, b)


@pytest.fixture(scope='module')
def draws(): return {c: pop.draw(c, 6000) for c in 'FGKM'}


N = 6000
def test_occurrence_rates(draws):
    """Published value, what we accept. Ranges cover the spread between papers, not only one paper's error."""
    d, k, m = draws['G'][0], draws['K'][0], draws['M'][0]
    big = lambda x, lo, hi: np.sum((x['mass'] > 30) & (x['kind'] == 4) & (x['a'] > lo) & (x['a'] < hi)) / N
    assert 1.2 < pop.rate(d, N, (.5, 16), (.78, 400)) < 2.1                    # 1.67 (+.21 -.16); 1.26 in 2308.00103
    assert 1.6 < pop.rate(k, N, (.5, 16), (.78, 400)) < 2.9                    # 2.56 (+.29 -.24); 1.61
    assert 2.0 < pop.rate(m, N, (1, 4), (.5, 200)) < 2.7                       # 2.5 +- 0.2
    assert 0.35 < np.unique(d['star'][(d['radius'] > 1) & (d['radius'] < 4) & (d['period'] < 400)]).size / N < 0.60   # 0.30, 0.56
    assert 0.10 < (big(d, 2, 8) + big(k, 2, 8)) / 2 < 0.19                     # 14 per 100 stars
    assert 0.04 < (big(d, 8, 32) + big(k, 8, 32)) / 2 < 0.12                   # 9 per 100
    assert 0.003 < np.sum((d['mass'] > 60) & (d['period'] < 10)) / N < 0.011   # 0.4 to 1 %


def test_radius_valley(draws):
    d = {c: np.concatenate([draws[k][0][c] for k in 'GK']) for c in pop.COLS}
    slope, _ = pop.valley_slope(d); assert -0.14 < slope < -0.05               # -0.10 +- 0.03
    ok = (d['kind'] == 1) & (d['period'] < 100) & (d['period'] > 1)
    r = np.log10(d['radius'][ok]) + 0.10 * np.log10(d['period'][ok] / 10); h = np.histogram(r, np.log10([1.2, 1.7, 1.75, 2.05, 2.1, 2.8]))[0] / np.diff(np.log10([1.2, 1.7, 1.75, 2.05, 2.1, 2.8]))
    assert h[2] < 0.8 * h[0] and h[2] < 0.8 * h[4], h


def test_siblings_are_alike(draws):
    d = draws['G'][0]; ok = (d['kind'] == 1) & (d['period'] < 200); s, r = d['star'][ok], np.log(d['radius'][ok])
    same = s[1:] == s[:-1]; c = np.corrcoef(r[1:][same], r[:-1][same])[0, 1]; assert 0.25 < c < 0.8


def test_outer_giants_go_with_inner_families(draws):
    d = {c: np.concatenate([draws[k][0][c] + (N * 9 * i if c == 'star' else 0) for i, k in enumerate('GK')]) for c in pop.COLS}
    inner = set(d['star'][(d['mass'] > 2) & (d['mass'] < 30) & (d['a'] < 1)]); outer = set(d['star'][(d['mass'] > 30) & (d['a'] > .23) & (d['a'] < 10)])
    assert 1.15 < len(inner & outer) / len(inner) / (len(outer) / (2 * N)) < 3.0   # 41 % against 17.6 %, 1.7 sigma


def test_metals_make_giants():
    f = lambda z: np.mean([any(p.kind == 'giant' for p in sy.mature(1.0, z, 5000 + k)['planets']) for k in range(1500)])
    assert 2.0 < f(0.2) / f(-0.2) < 7                                          # 10^(2 x 0.4) = 6.3 for detected ones, softened near saturation


def test_transit_multiplicity(draws):
    d = {c: np.concatenate([draws[k][0][c] + (N * i if c == 'star' else 0) for i, k in enumerate('FGK')]) for c in pop.COLS}
    m = pop.transits(d, 3 * N)[1]; r = m[2:5] / m[1]
    assert 0.18 < r[0] < 0.42 and 0.04 < r[1] < 0.17, r                        # Kepler 0.211, 0.073, 0.026: ours has too many pairs


def test_resonances_break_with_age():
    f = pop.near_resonance(1.0, (50, 5000), 700); assert f[50] > 0.42 and f[5000] < 0.27   # 0.70 +- .15, 0.15 +- .02


def test_old_debris_is_mostly_too_faint_to_see():
    b = [max([x.lum for x in sy.generate(1.0, 0.0, 4500, 7000 + k).belts], default=0) for k in range(500)]
    assert 0.08 < np.mean(np.array(b) > 5e-6) < 0.30                           # 17 %
    y = [max([x.lum for x in sy.generate(1.8, 0.0, 25, 7000 + k).belts], default=0) for k in range(300)]
    assert max(y) <= 8e-3 and np.median(y) > 5 * np.median(b)


def test_the_solar_system_is_an_ordinary_draw(draws):
    """Light inner planets beyond 0.25 au and a Jupiter at 3-8 au: about 1 in 150 G stars here."""
    d = draws['G'][0]; hit = 0
    for s in np.unique(d['star'][(d['mass'] > 150) & (d['a'] > 3) & (d['a'] < 8)]):
        q = d['star'] == s; a, r = d['a'][q], d['radius'][q]; inn = a < 2; hit += inn.sum() >= 3 and a[inn].min() > .25 and r[inn].max() < 1.6
    assert hit / N > 0.002, hit


def test_second_stars():
    """Kepler-16-like pair: nothing inside the critical orbit, 0.64 au. A pair at 20 au: planets kept close, and fewer of them."""
    s, p = sy.binary_limits(0.224, 0.16, 0.23); assert abs(p / 0.64 - 1) < 0.05
    for k in range(200):
        for q in sy.generate(0.9, 0.0, 4000, k, (0.224, 0.16, 0.23)).planets: assert q.a * (1 - q.e) > p
    lim = sy.binary_limits(20, 0.4, 0.4)[0]; c = [sy.generate(1.0, 0.0, 4000, k, (20, 0.4, 0.4)).planets for k in range(400)]
    assert all(q.a < lim for x in c for q in x) and np.mean([len(x) > 0 for x in c]) < 0.5
    assert sy.generate(1.0, 0.0, 1.0, 5, (20, 0.4, 0.4)).disc.r_mm <= 0.5 * lim
