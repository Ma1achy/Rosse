"""The star's wind at a planet, its gusts and eruptions, and what they do to the magnetosphere. A function of time and seed: no history.
APPROXIMATE throughout: scaling laws. Units: km/s, per cm^3, nT, nPa, au, W."""
import numpy as np
MP, MU0 = 1.6726e-27, 4e-7 * np.pi
def _n1(t, seed, k=0):
    """Smooth seeded noise in time, about -1..1, unit period."""
    i = np.floor(t); f = t - i; f = f*f*(3 - 2*f); r = lambda q: np.random.default_rng([int(seed), k, int(q) + 2**31]).uniform(-1, 1); return r(i) * (1 - f) + r(i + 1) * f

def star_wind(star, dist_au, t=0.):
    """star: mdot (Sun = 1), speed at infinity (km/s), B0 surface open field (G), radius (Sun=1), spin days, eruptions per day, seed.
    Speed follows a slow rise, density from mass loss, field a spiral. Returns dict at time t (s)."""
    s = {'mdot': 1., 'v': 430., 'B0': 1.6, 'radius': 1., 'spin': 26., 'cme': .03, 'seed': 1, **star}; d = dist_au; day = t / 86400.
    v = s['v'] * np.sqrt(max(np.log(max(d * 215 / s['radius'], 3) / 2), .3) / np.log(107.)) * (1 + .28 * _n1(day / 3.5, s['seed'], 1) + .05 * _n1(day * 24, s['seed'], 2))
    n = 6.5 * s['mdot'] / d**2 * (430. / v) * np.exp(.45 * _n1(day / 1.3, s['seed'], 3) + .2 * _n1(day * 40, s['seed'], 4))
    Br = s['B0'] * 1e5 * (s['radius'] / 215. / d)**2; Bphi = Br * (2 * np.pi / (s['spin'] * 86400)) * d * 1.496e8 / v
    clock = np.pi * (.5 + .55 * _n1(day * 9, s['seed'], 5) + .25 * _n1(day * 48, s['seed'], 6)); front = 0.
    for k in range(int(np.floor(day)) - 5, int(np.floor(day)) + 1):                                # eruptions hashed by day of birth
        rng = np.random.default_rng([int(s['seed']), 99, k + 2**31])
        for _ in range(rng.poisson(s['cme'])):
            born, vc, B = k + rng.random(), rng.lognormal(np.log(750), .45), rng.lognormal(np.log(18), .5); arr = born + d * 1.496e8 / vc / 86400; q = (day - arr) * vc / 750 / max(d, .02)**.5
            if 0 < q < 1.3: e = np.exp(-q * 1.2); v += (vc - v) * e if vc > v else 0; n *= 1 + 3 * e; Br *= 1 + 2 * e; Bphi += B * 1.4 * e / max(d, .02)**1.3; clock = np.pi * (1 - .8 * q); front = max(front, e)
    B = np.hypot(Br, Bphi); p = MP * n * 1e6 * (v * 1e3)**2 * 1e9
    return dict(v=v, n=n, B=B, clock=clock, pdyn=p + B**2 * 1e-18 / (2 * MU0) * 1e9, Bz=B * np.cos(clock), eruption=front)

def magnetopause(Beq_nT, w, inner=0.):
    """Subsolar distance in radii: wind pressure against the squeezed dipole. `inner` = extra plasma pressure as a share, falling as r^-4 (moons).
    Constant 1.44 sets Earth to 10.2 at 2 nPa (Shue et al. 1998)."""
    if Beq_nT <= 0: return 0.
    f = lambda r: ((1.44 * 2 * Beq_nT * 1e-9 / 1.0 / r**3)**2 / (2 * MU0) * 1e9) * (1 + inner * r**2) - w['pdyn']
    lo, hi = .3, 3000.
    for _ in range(80): m = (lo * hi)**.5; lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    return lo
def bow_shock(rmp): return 1.3 * rmp
def tail_radius(rmp): return 2.2 * rmp

def coupling(w):
    """Newell et al. 2007 rate, 1 = ordinary wind (400 km/s, 5 nT, 90 degrees)."""
    return (w['v'] / 400)**(4 / 3) * (w['B'] / 5)**(2 / 3) * (abs(np.sin(w['clock'] / 2)) / .7071)**(8 / 3)
def storm_index(c):
    """0-9, like Kp, from the coupling rate (OURS: 1 -> 2.2, 5 -> 6, 12 -> 8.3)."""
    return float(9 * (1 - np.exp(-.28 * c**.85)) if c > 0 else 0)
def oval(rmp, kp, open_dipole=True):
    """Colatitude (degrees) of the open-field edge and of the outer (equatorward) edge at midnight.
    The last closed line reaches about 1.0-1.6 rmp at quiet; storms open more flux. Earth: 65.2 - 1.04 Kp for the outer edge (SECONDHAND)."""
    if rmp <= 1.02: return 90., 90.
    s = min(1., (1.02 / rmp)**.5 * (.92 + .035 * kp)); a = np.degrees(np.arcsin(s)); return float(a), float(min(90., a + 6. + .55 * kp))
def power(c, rmp, radius, B_eq, w):
    """Electron power (W) into both ovals: 1 % of the wind's power on the magnetosphere's face, scaled by coupling. Earth, ordinary wind: about 2e10 W."""
    A = np.pi * (1.5 * rmp * radius)**2; return .0033 * A * .5 * MP * w['n'] * 1e6 * (w['v'] * 1e3)**3 * c**.9

def io_power(B_eq_T, radius, moon_r, moon_R, spin_s, orbit_s, plasma_n_cc=2000., ion=22.):
    """Alfven-wing power of a moon in a planet's turning field (W): E^2 x length x conductance (Neubauer). Io: about 1e12 W in both wings, a few percent of it in electrons."""
    B = B_eq_T / moon_r**3; v = (2*np.pi/spin_s - 2*np.pi/orbit_s) * moon_r * radius; rho = plasma_n_cc * 1e6 * ion * MP; vA = B / np.sqrt(MU0 * rho); return 4 * np.pi * moon_R**2 * (v * B)**2 / (MU0 * vA) * .5

def substorm(t, onset):
    """Storm clock: minutes from onset to a set of drivers. Growth 60 min, brightening 3 min, expansion 30-60 min, recovery 2 h (Akasofu's cycle)."""
    m = (t - onset) / 60.; S = lambda a, b: float(np.clip((m - a) / (b - a), 0, 1)**2 * (3 - 2 * np.clip((m - a) / (b - a), 0, 1)))
    return dict(minutes=m, growth=S(-60, 0), bright=S(-.5, 2.5) * (1 - .6 * S(25, 70)) , fold=S(0, 5) * (1 - S(35, 80)), expand=S(1, 30), patches=S(25, 60) * (1 - S(120, 180)), end=S(60, 150))

def air_loss(mass, radius, rmp, w, c=1., pressure_pa=None):
    """Mass of air carried off by the wind (kg/s) and, given the surface pressure, the age of the air against it (Gyr). For the body record.
    A share of the wind's power on the obstacle lifts air to escape: 0.4 % for a bare planet, 0.002 % of the far larger magnetosphere of a shielded one
    (set to Mars, 2-3 kg/s, and Earth, 1-2 kg/s; PRIOR). So a field changes how air leaves more than how much: about equal for Earth and Mars today."""
    G = 6.674e-11; lift = G * mass / radius; f = .5 * MP * w['n'] * 1e6 * (w['v'] * 1e3)**3; bare = rmp <= 1.02; A = np.pi * ((1.2 if bare else 1.0 * rmp) * radius)**2; rate = f * A * (.004 if bare else 2e-5 * max(c, .1)) / lift
    return rate, (None if pressure_pa is None else pressure_pa * 4 * np.pi * radius**2 / (G * mass / radius**2) / max(rate, 1e-9) / 3.156e16)
