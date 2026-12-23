"""One planetary system from star mass, [Fe/H], age and a 64-bit key. Every number is a function of (inputs, key, time).

The final, mature system is drawn first; youth is then a closed-form path that ends there. So any age can be asked for in any
order. Statistical targets, sources and field meanings are in photoreal/docs/objects/discs-systems.md.
"""
from dataclasses import dataclass, field, asdict
import math
from core import *
from interior import core_radius, core_mass, radius, t_internal, t_equilibrium
from evolve import evolve
import orbits

HOT, COMPACT, ROCKY, ICY, GIANT = 'hot_giant', 'compact', 'rocky', 'icy', 'giant'


@dataclass
class Moon:
    index: int; mass: float; radius: float; density: float; water: float      # Mearth, km, g/cm3, fraction
    a: float; e: float; inc: float; node: float; peri: float; phase0: int; rate: int   # km, rad (planet's equator frame)
    tidal_heat: float                                                        # W/m2
    origin: str                                                              # disc | impact | captured


@dataclass
class Ring:
    inner: float; outer: float; tau: float; ice: float; mass: float          # km, km, normal optical depth, 0-1, kg


@dataclass
class Planet:
    index: int; kind: str
    mass: float; radius: float; density: float                               # Mearth, Rearth, g/cm3
    iron: float; rock: float; water: float; gas: float                       # mass fractions, sum 1
    metals: float                                                            # heavy-element fraction of the gas envelope
    a: float; e: float; inc: float; node: float; peri: float                 # au, rad (system frame)
    phase0: int; rate: int; period: float                                    # u64 turns, u64 turns per tick, days
    spin_rate: int; spin_period: float; tilt: float; spin_az: float; locked: bool   # hours, rad
    j2: float; oblate: float
    flux: float; t_eq: float; t_int: float; bond: float                      # Earth units, K, K, Bond albedo
    air: str; pressure: float                                                # main gases, bar (rocky surfaces)
    hill: float; a_birth: float                                              # au
    embryos: int
    resonance: str = ''
    alive: bool = True
    moons: list = field(default_factory=list)
    ring: Ring = None


@dataclass
class Belt:
    r: float; width: float; height: float; inc: float; node: float           # au, FWHM au, H/r, rad
    e: float; peri: float
    mass: float; tau: float; lum: float                                      # dust Mearth, peak normal optical depth, Ldust/Lstar
    ice: float; parent: str
    clump: float; clump_planet: int                                          # resonant clump contrast, planet index or -1


@dataclass
class Disc:
    phase: str                                                               # core 0 I flat II transition none
    dust: float; gas: float                                                  # Mearth
    rc: float; r_in: float; cavity: float; r_mm: float                       # au
    gamma: float; h100: float; flare: float                                  # surface density slope, gas H(100 au) au, H ~ r^flare
    alpha: float; h_mm: float                                                # turbulence, H(large)/H(gas)
    accretion: float                                                         # Msun/yr
    outburst: float                                                          # times quiet accretion now
    envelope: float; infall: float; cavity_angle: float                      # Msun, Msun/yr, full opening angle rad
    warp_r: float; warp_tilt: float; warp_az: float
    gaps: list = field(default_factory=list)                                 # (r, width, depth gas, depth mm, planet or -1)
    spirals: list = field(default_factory=list)                              # (planet, r, phase0, rate, mass ratio)
    arcs: list = field(default_factory=list)                                 # (r, dr, half length rad, contrast, phase0, rate)
    planet_discs: list = field(default_factory=list)                         # (planet, radius au, dust Mearth)


@dataclass
class System:
    key: int; star_mass: float; feh: float; age: float
    lum: float; star_radius: float; teff: float; phase: str; accretion_lum: float
    arch: str; solids: float; disc_life: float; birth_dust: float
    planets: list; belts: list; disc: Disc


# ---------------------------------------------------------------- mature system

def giant_chance(m, feh):
    """Chance of at least one giant (30 Mearth to 20 MJ, 0.1-100 au). 27 % for Sun-like stars, [18] in the notes."""
    return clamp(0.225 * min(m, 2.0)**1.1 * (1 if m < 2 else (m / 2)**-1.5) * 10**(1.7 * clamp(feh, -1.0, 0.5)), 0.0, 0.85)


def compact_chance(m, feh, cold):
    """Chance of a tight inner family of planets."""
    p = clamp(0.29 * m**-1.15, 0.05, 0.95) if m < 1.4 else 0.197 * (m / 1.4)**-2.5
    return clamp(p * 10**(0.35 * clamp(feh, -1.5, 0.5)) * (1.75 if cold else 0.87), 0, 0.95)


def valley(period, m):
    """Radius of the gap between stripped and gas-wrapped planets, Rearth."""
    return 1.86 * (period / 10)**-0.10 * m**0.15


def hill_mutual(m1, m2, a1, a2, mstar):
    return ((m1 + m2) / (3 * mstar * MSUN_E))**(1 / 3) * (a1 + a2) / 2


def kepler_days(a, m):
    return 365.25 * math.sqrt(a**3 / m)


def kepler_au(p, m):
    return (m * (p / 365.25)**2)**(1 / 3)


def snow_line(m):
    """Birth snow line of the disc, au. 2.7 for the Sun, PRIOR."""
    return 2.7 * m**1.2


def _giants(rng, m, feh):
    """[(a, mass, e)] of giants."""
    out = []
    if rng.u(S.ARCH, 0, 0) < 0.0055 * 10**(1.7 * clamp(feh, -1, 0.5)) * min(m, 1.2)**1.0:
        p = power(rng.u(S.GIANT, 60, 0), 1.0, 10, 0.9)
        out.append((kepler_au(p, m), power(rng.u(S.GIANT, 60, 1), 80, 1600, -0.2), 0.0 if p < 5 else 0.05 * rng.u(S.GIANT, 60, 2)))
    p1 = giant_chance(m, feh)
    if rng.u(S.ARCH, 0, 1) < p1:
        n = 1 + (rng.u(S.GIANT, 61, 0) < 0.38) + (rng.u(S.GIANT, 61, 1) < 0.12)
        # Broken power law in period, +0.65 below and -0.65 above 1600 d; heavier hosts put giants farther out.
        aa = sorted(broken_power(rng.u(S.GIANT, k, 0), 0.1, 3.8 * m**0.5, 100.0, 0.95, -0.80) for k in range(n))
        lo = 0.0
        for k, a in enumerate(aa):
            mass = power(rng.u(S.GIANT, k, 1), 30, 20 * MJUP, -0.45) * (1 if m > 0.6 else (m / 0.6)**0.6)
            # Warm and cold giants: Beta(1.0, 2.79) (2510.02591, SECONDHAND), calmer when there are several.
            e = (1 - (1 - rng.u(S.GIANT, k, 2))**(1 / 2.79)) * (1.0 if n == 1 else 0.45)
            a = max(a, lo * (1.35 + 0.4 * rng.u(S.GIANT, k, 3)))
            out.append((a, mass, min(e, 0.85))); lo = a
    return out


def _compact(rng, m, feh, a_max):
    """A tight inner family: like sizes, even spacing. [(a, core mass)]"""
    n = 2 + poisson(rng.u(S.INNER, 0, 0), 2.9 - 1.3 * smoothstep(0.35, 0.95, m), 7)
    p = 10**(0.95 + 0.42 * rng.n(S.INNER, 0, 1)) * m**0.15
    p = max(p, 0.6)
    size = math.log10(4.7 * m**0.5) + 0.34 * rng.n(S.INNER, 0, 2)          # log10 of this family's typical core, Mearth
    gap = 21.0 * math.exp(0.30 * rng.n(S.INNER, 0, 3))                       # typical spacing, mutual Hill radii
    out, a = [], kepler_au(p, m)
    for k in range(n):
        core = 10**clamp(size + 0.22 * rng.n(S.INNER, k + 1, 0), -0.9, 1.3)
        if k:
            prev = out[-1]
            d = max(gap * math.exp(0.30 * rng.n(S.INNER, k + 1, 1)), 9.0)
            x = d * ((prev[1] + core) / (3 * m * MSUN_E))**(1 / 3) / 2
            a = prev[0] * (1 + min(x, 0.45)) / (1 - min(x, 0.45))
        if a > a_max: break
        out.append((a, core))
    return out


def _rocky(rng, m, feh, a_min, a_max):
    """Loose, light inner planets, as in our own system. [(a, mass)]"""
    n = 1 + poisson(rng.u(S.INNER, 32, 0), 2.6, 6)
    a = 0.52 * m**0.8 * math.exp(0.42 * rng.n(S.INNER, 32, 1))
    size = math.log10(0.38 * m**0.5) + 0.25 * rng.n(S.INNER, 32, 2)
    out = []
    for k in range(n):
        mass = 10**clamp(size + 0.42 * rng.n(S.INNER, 33 + k, 0), -2.0, 0.6)
        if k:
            d = max(33 * math.exp(0.30 * rng.n(S.INNER, 33 + k, 1)), 12)
            x = d * ((last + mass) / (3 * m * MSUN_E))**(1 / 3) / 2
            a = a * (1 + min(x, 0.4)) / (1 - min(x, 0.4))
        last = mass
        if a > a_max: break
        if a > a_min: out.append((a, mass))
    return out


def _icy(rng, m, feh, giants, a_in):
    """Neptune-class and smaller planets beyond the snow line. [(a, mass)]"""
    n = poisson(rng.u(S.OUTER, 0, 0), 0.85 * clamp(m, 0.2, 1.5)**0.3 * 10**(0.3 * clamp(feh, -1, 0.5)), 5)
    far = max([g[0] for g in giants if g[0] > 1], default=0)
    out = []
    for k in range(n):
        lo = max(snow_line(m), a_in * 1.6)
        if far and rng.u(S.OUTER, k + 1, 2) < 0.75: lo = far * 1.45           # most sit outside the giants, as ours do
        hi = max(45 * m**0.3, lo * 2.5)
        out.append((power(rng.u(S.OUTER, k + 1, 0), lo, hi, 0.0), 10**clamp(math.log10(8.5 * m**0.5) + 0.38 * rng.n(S.OUTER, k + 1, 1), -0.5, 1.5)))
    return out


def _settle_down(bodies, m):
    """Enforce spacing. Each pair needs (peri of outer - apo of inner) >= K mutual Hill radii: K = 8 for small planets,
    6.5 with a giant (two bodies alone need 2 sqrt 3). First calm the orbits, then drop the lighter body."""
    bodies = sorted(bodies, key=lambda b: b['a'])
    i = 0
    while i + 1 < len(bodies):
        p, q = bodies[i], bodies[i + 1]
        rh = hill_mutual(p['m'], q['m'], p['a'], q['a'], m)
        k = 6.5 if max(p['m'], q['m']) > 30 else 8.0
        room = q['a'] - p['a'] - k * rh
        if room <= 0:
            del bodies[i + 1 if q['m'] <= p['m'] else i]; i = max(i - 1, 0); continue
        need = p['a'] * p['e'] + q['a'] * q['e']
        if need > room:
            f = room / need
            if f < 0.12 and max(p['e'], q['e']) > 0.35:                      # an eccentric giant clears its neighbours
                del bodies[i + 1 if q['m'] <= p['m'] else i]; i = max(i - 1, 0); continue
            p['e'] *= f; q['e'] *= f
            i = max(i - 1, 0) if i else 1; continue
        i += 1
    return bodies


def _calm(rng, bodies, m):
    """Giants force eccentricities on the rest over 1e4 years. Take the largest each will reach from secular theory and require
    orbits to stay 3 mutual Hill radii apart even then: first calm the pair's giants, then drop the lighter body."""
    for tries in range(8):
        if len(bodies) < 2: break
        node = [_axis(rng, S.ORBIT, k, 6) for k in range(len(bodies))]
        e = orbits.Secular(m, [b['m'] / MSUN_E for b in bodies], [b['a'] for b in bodies], [b['e'] for b in bodies], [0.0] * len(bodies), node, [0.0] * len(bodies)).e_max()
        bad = None
        for i in range(len(bodies) - 1):
            p, q = bodies[i], bodies[i + 1]
            if q['a'] * (1 - e[i + 1]) - p['a'] * (1 + e[i]) < 3 * hill_mutual(p['m'], q['m'], p['a'], q['a'], m): bad = i; break
        if bad is None: break
        if tries < 3:
            for b in bodies: b['e'] *= 0.6
        else: del bodies[bad + 1 if bodies[bad + 1]['m'] <= bodies[bad]['m'] else bad]
    return bodies


def _axis(rng, *addr):
    return 2 * math.pi * rng.u(*addr)


def binary_limits(ab, eb, mu):
    """(largest stable orbit round one star, smallest round both), au. Holman & Wiegert 1999 fits, coefficients PRIOR. mu = m2/(m1+m2)."""
    s = (0.464 - 0.380 * mu - 0.631 * eb + 0.586 * mu * eb + 0.150 * eb**2 - 0.198 * mu * eb**2) * ab
    p = (1.60 + 5.10 * eb - 2.22 * eb**2 + 4.12 * mu - 4.27 * eb * mu - 5.09 * mu**2 + 4.61 * eb**2 * mu**2) * ab
    return max(s, 0.0), p


def _companion(rng, bodies, companion):
    """Planets a second star leaves alone. Closer than 1 au they circle both; wider, one star, and are rarer: 15 % of the usual
    number at 10 au, all of it beyond 200 au (Moe & Kratter 2021, SECONDHAND)."""
    ab, eb, mu = companion; s, p = binary_limits(ab, eb, mu)
    if ab < 1: return [b for b in bodies if b['a'] * (1 - b['e']) > 1.1 * p]
    keep = clamp(0.15 + 0.85 * math.log10(ab / 10) / math.log10(20), 0.0 if ab < 3 else 0.15, 1)
    if rng.u(S.ARCH, 0, 7) > keep: return []
    return [b for b in bodies if b['a'] * (1 + b['e']) < 0.85 * s]


def mature(m, feh, key, companion=None):
    """The settled system: what it becomes. Ages enter only in `at`. companion = (au, eccentricity, m2/(m1+m2)); m is then the mass orbited."""
    rng = Rand(key)
    giants = _giants(rng, m, feh)
    hot = [g for g in giants if g[0] < 0.11 * m**(1 / 3)]
    cold = [g for g in giants if g not in hot]
    first = min([g[0] * (1 - g[2]) for g in cold], default=1e9)
    # The coupling to outer giants raises the chance, 1.35 : 0.93, giving 42 % against 28-ish % style odds; see the notes.
    compact = not hot and rng.u(S.ARCH, 0, 2) < compact_chance(m, feh, any(1 < g[0] < 10 for g in cold))
    lim = min(first * 0.62, 1.1 * m**0.5 if compact else 2.4 * m**0.7)
    bodies = [dict(a=a, m=mm, e=e, kind=HOT if (a, mm, e) in hot else GIANT) for a, mm, e in giants]
    arch = 'compact' if compact else 'hot_giant' if hot else 'rocky'
    inner = []
    if compact:
        inner = [dict(a=a, m=c, e=None, kind=COMPACT) for a, c in _compact(rng, m, feh, lim)]
        top = inner[-1]['a'] if inner else 0.1
        if rng.u(S.ARCH, 0, 3) < 0.30:
            inner += [dict(a=a, m=c, e=None, kind=ROCKY) for a, c in _rocky(rng, m, feh, top * 1.5, lim)]
    elif not hot or rng.u(S.ARCH, 0, 3) < 0.2:
        if rng.u(S.ARCH, 0, 4) < clamp(0.62 * m**-1.2, 0, 0.75):
            inner = [dict(a=a, m=c, e=None, kind=ROCKY) for a, c in _rocky(rng, m, feh, 0.15 if not hot else 0.4, lim)]
        if not inner: arch = 'giant' if giants else 'bare'
    bodies += inner
    a_in = max([b['a'] for b in inner], default=0.3)
    bodies += [dict(a=a, m=c, e=None, kind=ICY) for a, c in _icy(rng, m, feh, cold, a_in)]
    bodies.sort(key=lambda b: b['a'])
    # Excitement falls with the number of inner planets: e about 0.25 for one, 0.03 for five (He et al. 2020 trend).
    n = max(len(inner), 1)
    sig_e = min(0.25, 0.031 * (max(n, 1) / 5)**-1.74)
    for j, b in enumerate(bodies):
        if b['e'] is None:
            b['e'] = min(rayleigh(rng.u(S.ORBIT, j, 0), sig_e), 0.7)
            if b['a'] < 0.05: b['e'] *= 0.2                                  # tides
    bodies = _settle_down(bodies, m)
    if giants: bodies = _calm(rng, bodies, m)
    if companion: bodies = _companion(rng, bodies, companion)
    sig_i = clamp(math.radians(1.8) * (max(n, 1) / 5)**-1.9, math.radians(0.5), math.radians(18))
    chain = compact and rng.u(S.ARCH, 0, 5) < 0.85                           # born in a resonant chain
    keeps = chain and rng.u(S.ARCH, 0, 6) < 0.06                             # and still in it
    planets = []
    for j, b in enumerate(bodies):
        b['inc'] = rayleigh(rng.u(S.ORBIT, j, 1), sig_i)
        b['node'], b['peri'] = _axis(rng, S.ORBIT, j, 2), _axis(rng, S.ORBIT, j, 3)
        planets.append(_planet(rng, b, j, m, feh))
    shift = _chain([p for p in planets if p.kind == COMPACT], m) if chain else {}
    if keeps:
        for p in planets:
            if p.index in shift:
                f, p.resonance = shift[p.index]; p.a *= f; p.period = kepler_days(p.a, m); p.rate = orbits.rate_word(p.period * DAY)
    sysm = dict(planets=planets, arch=arch, chain=chain, keeps=keeps, shift=shift, companion=companion)
    sysm['heavy'] = sum(p.mass * (1 - p.gas) + p.mass * p.gas * p.metals for p in planets)
    return sysm


RATIOS = ((2, 1), (3, 2), (4, 3), (5, 4))


def _chain(ps, m):
    """Where each planet would sit in a resonant chain, as {index: (factor on a, 'u:v')}. Each neighbour goes to the nearest
    first-order ratio, 0.4 % wide of it. Worked out once from the mature layout, so it cannot flip while planets move."""
    out, inner = {}, None
    for q in ps:
        a = q.a
        if inner is not None:
            r = q.period / inner[1]
            u, v = min(RATIOS, key=lambda x: abs(math.log(r * x[1] / x[0])))
            t = inner[1] * u / v * 1.004; a_new = kepler_au(t, m)
            # Too far to have been caught, or tighter than two planets can bear: left alone.
            if r < 2.6 and a_new - inner[0] > 6 * hill_mutual(inner[2], q.mass, inner[0], a_new, m):
                out[q.index] = (a_new / q.a, f'{u}:{v}'); a = a_new
        inner = (a, kepler_days(a, m), q.mass)
    return out


def _planet(rng, b, j, m, feh):
    a, mass, kind = b['a'], b['m'], b['kind']
    pre = rng.n(S.PLANET, j, 0), rng.n(S.PLANET, j, 1), rng.n(S.PLANET, j, 2)
    period = kepler_days(a, m)
    snow = snow_line(m)
    iron = clamp(0.32 * 10**(0.10 * pre[0]) + (0.25 if rng.u(S.PLANET, j, 3) < 0.04 else 0), 0.05, 0.75)
    gas = metals = 0.0
    if kind in (COMPACT, ROCKY):
        # Dry inside, a few per cent of water-rich migrants among the larger ones.
        water = 0.0003 * 10**(0.8 * pre[1]) if rng.u(S.PLANET, j, 4) > (0.15 if kind == COMPACT else 0.03) else 0.05 + 0.4 * rng.u(S.PLANET, j, 5)
        if mass > 1.2:
            gas = clamp(0.0062 * (mass / 4)**0.4 * 10**(0.36 * pre[2]), 0.001, 0.15)
            mass = mass / (1 - gas)
    elif kind == ICY:
        water = 0.35 + 0.3 * rng.u(S.PLANET, j, 5)
        gas = clamp(0.09 * (mass / 14)**1.1 * 10**(0.25 * pre[2]), 0, 0.4) if mass > 2 else 0.0
        metals = 0.2 if gas else 0
    else:
        water = 0.45 if a > 0.6 * snow or kind == HOT else 0.2
        # Heavy elements: 57.9 Mearth (M/MJ)^0.61, scatter 0.25 dex (Thorngren et al. 2016, SECONDHAND), scaled with the star.
        z = 57.9 * (mass / MJUP)**0.61 * 10**(0.17 * pre[1] + 0.3 * feh) * 0.62
        # Mostly solid at 30 Mearth, a fifth at Saturn's mass, a twentieth at Jupiter's (OURS, set on those two).
        core = mass * clamp(0.8 * (mass / 30)**-1.1 * 10**(0.12 * pre[2]), 0.003, 0.85)
        z = clamp(z, core, 0.9 * mass)
        gas = 1 - core / mass
        metals = (z - core) / (gas * mass)
    water = min(water, 0.95 - iron) if kind in (COMPACT, ROCKY) else water
    iron = iron if kind in (COMPACT, ROCKY) else iron * (1 - water)
    solid = 1 - gas
    p = Planet(index=j, kind=kind, mass=mass, radius=0, density=0, iron=iron * solid, rock=(1 - iron - water) * solid, water=water * solid,
               gas=gas, metals=metals, a=a, e=b['e'], inc=b['inc'], node=b['node'], peri=b['peri'],
               phase0=int(rng.u(S.ORBIT, j, 4) * 2**64), rate=orbits.rate_word(period * DAY), period=period, spin_rate=0, spin_period=0, tilt=0,
               spin_az=0, locked=False, j2=0, oblate=0, flux=0, t_eq=0, t_int=0, bond=0, air='', pressure=0, hill=0, a_birth=a, embryos=1)
    if kind == COMPACT:                                                      # formed farther out and came in with the gas
        p.a_birth = a * (1.5 + 4 * rng.u(S.ORBIT, j, 5))
    elif kind == HOT:
        p.a_birth = 2 + 4 * rng.u(S.ORBIT, j, 5)
    elif kind in (GIANT, ICY):
        p.a_birth = a * (1.05 + 0.5 * rng.u(S.ORBIT, j, 5))
    if kind in (COMPACT, ROCKY) and p.mass < 12:
        p.embryos = 1 + min(poisson(rng.u(S.EMBRYO, j, 0), 2.2 * p.mass**0.35, 7), 7)
    return p


# ---------------------------------------------------------------- the clock

def star_growth(m, age):
    """Mass now over final mass; half-life of the infall 0.10 Myr (Orion envelopes 0.05-0.07, class counts longer)."""
    return 1 - 2**(-max(age, 1e-3) / 0.10)


def disc_life(rng, m):
    """Drawn once: t = -tau ln u, tau 7 Myr for low mass, 3 Myr above 2 Msun, cut to 0.5-25 Myr."""
    tau = 7 + (3 - 7) * smoothstep(0.8, 2.2, m)
    return clamp(-tau * math.log(rng.u(S.DISC, 0, 0)), 0.5, 25)


def merge_times(rng, p, t_disc):
    """Giant impacts: a rocky planet's last pieces join between the end of the disc and about 100 Myr."""
    n = p.embryos
    tau = 25.0 if p.kind == ROCKY else 6.0
    return sorted((t_disc + tau * -math.log(rng.u(S.EMBRYO, p.index, 8 + k)) for k in range(n - 1)))


def embryo_parts(rng, p):
    """Mass shares of the pieces: the first is the largest."""
    w = [1.0] + [0.15 + 0.6 * rng.u(S.EMBRYO, p.index, 24 + k) for k in range(p.embryos - 1)]
    s = sum(w)
    return [x / s for x in w]


def strip_time(rng, p, m):
    """When starlight has blown the envelope off, Myr; inf if it stays. Small cores under the valley lose it, and those
    just under it last."""
    if p.gas <= 0 or p.kind not in (COMPACT, ROCKY): return math.inf
    solid = p.mass * (1 - p.gas)
    r_core = core_radius(solid, p.iron / (1 - p.gas), p.water / (1 - p.gas))
    edge = 0.88 * valley(p.period, m) * 10**(0.030 * rng.n(S.PLANET, p.index, 6))
    if r_core > edge: return math.inf
    return clamp(60 * math.exp(9 * (r_core / edge - 0.8)), 10, 3000)


def at(sysm, m, feh, key, age, belts=True):
    """The system at one age (Myr since the core began to collapse)."""
    rng = Rand(key)
    f = star_growth(m, age)
    now = max(m * f, 0.02)
    star = evolve(m if age > 1 else max(now, 0.02), max(age, 0.05), feh)
    life = disc_life(rng, m)
    lum, rad = star.lum, max(star.radius, 1e-3)
    planets, prev = [], None
    adia = m / max(star.mass, 0.05) if age > 1 else 1.0                       # orbits widen as a dying star sheds mass
    chain_end = life + 10**(2.05 + 0.35 * rng.n(S.EVENT, 0, 0))               # chains break around 110 Myr
    young = []
    for p0 in sysm['planets']:
        p = Planet(**{**p0.__dict__, 'moons': [], 'ring': None})
        # Growth and drift end with the gas. The start is staggered so discs already carry gaps at about 0.5 Myr.
        t0 = 0.12 + 0.5 * rng.u(S.EMBRYO, p.index, 1) * min(life, 3)
        g = smoothstep(0, 1, (age - 0.4 * t0) / max(min(3 * t0, life) - 0.4 * t0, 0.1)) if age < life else 1.0
        x = smoothstep(math.log(0.3 * life), math.log(life), math.log(max(age, 1e-3)))
        p.a = math.exp(math.log(p.a_birth) * (1 - x) + math.log(p.a) * x) * adia
        if p.index in sysm['shift'] and not sysm['keeps']:                    # held in the chain until it breaks
            w = 1 - smoothstep(math.log(chain_end) - 0.5, math.log(chain_end) + 0.5, math.log(max(age, 1e-3)))
            f, name = sysm['shift'][p.index]; p.a *= f**w
            if w > 0.9: p.resonance = name
        # Solids first, gas last: an envelope only gathers on a nearly finished core.
        gas = p0.mass * p0.gas * smoothstep(0.55, 1.0, g); solid = p0.mass * (1 - p0.gas) * max(g, 1e-3)**1.5
        p.mass = solid + gas; k = solid / p.mass / max(1 - p0.gas, 1e-9)
        p.iron, p.rock, p.water, p.gas = p0.iron * k, p0.rock * k, p0.water * k, gas / p.mass
        if g <= 0: continue
        young.append((p, p0, g))
    out = []
    for p, p0, g in young:
        parts = embryo_parts(rng, p0) if p0.embryos > 1 else [1.0]
        joins = merge_times(rng, p0, life)
        k = sum(age >= t for t in joins) + 1 if p0.embryos > 1 else 1        # pieces already in the main body
        waiting = parts[k:]
        if waiting and age > 0.3:
            total = p.mass; p.mass = total * sum(parts[:k])
            out.append((p, p0))
            for q, share in enumerate(waiting):
                e = Planet(**{**p.__dict__, 'moons': [], 'ring': None})
                e.index = p0.index + 64 * (k + q); e.mass = total * share; e.gas = 0.0; e.kind = 'embryo'
                s = 1 - p0.gas; e.iron, e.rock, e.water = p0.iron / s, p0.rock / s, p0.water / s
                side = 1 if q % 2 else -1
                rh = ((p.mass + e.mass) / (3 * m * MSUN_E))**(1 / 3)
                e.a = p.a * (1 + side * (7 + 5 * (q // 2) + 2 * rng.u(S.EMBRYO, p0.index, 40 + q)) * rh)
                if e.a <= 0.02: continue
                e.e = 0.02 + 0.06 * rng.u(S.EMBRYO, p0.index, 48 + q); e.inc = e.e / 2 + p.inc
                e.node, e.peri = _axis(rng, S.EMBRYO, p0.index, 56 + q), _axis(rng, S.EMBRYO, p0.index, 64 + q)
                e.phase0 = int(rng.u(S.EMBRYO, p0.index, 72 + q) * 2**64)
                out.append((e, None))
        else:
            out.append((p, p0))
    out.sort(key=lambda x: x[0].a)
    planets = [p for p, _ in out]
    for p in planets:
        p.period = kepler_days(p.a, max(now, 0.02) if age < 1 else star.mass or m); p.rate = orbits.rate_word(p.period * DAY)
    r_star_au = rad * RSUN / AU
    keep = []
    for p in planets:
        if star.phase in ('red_giant', 'agb', 'core_helium', 'white_dwarf', 'red_supergiant') and p.a / adia < _reach(m, star, age):
            continue                                                         # swallowed
        _climate(rng, p, m, lum, rad, star.teff, age, life)
        p.hill = p.a * (1 - p.e) * (p.mass / (3 * max(now, 0.02) * MSUN_E))**(1 / 3)
        _spin(rng, p, m, age)
        if p.kind != 'embryo' and age > min(life, 3): _moons(rng, p, m, age, life)
        keep.append(p)
    for i, p in enumerate(keep): p.alive = True
    solids = sysm['heavy']
    # Birth budget: Orion protostar discs hold tens of Mearth and envelopes feed them; planets take at most half (OURS).
    drawn = 95 * m**1.2 * 10**(0.45 * rng.n(S.DISC, 0, 1) + clamp(feh, -1.5, 0.5))
    budget = max(drawn, 2.0 * solids)
    disc = _disc(rng, sysm, keep, m, feh, age, life, budget, lum)
    bl = _belts(rng, sysm, keep, m, feh, age, life, budget, lum) if belts else []
    acc = 0.8 * 3.13e7 * now / rad * disc.accretion * disc.outburst          # 0.8 G M Mdot / R in Lsun, Mdot in Msun/yr
    return System(key=key, star_mass=star.mass if age > 1 else now, feh=feh, age=age, lum=lum, star_radius=rad, teff=star.teff, phase=star.phase,
                  accretion_lum=acc, arch=sysm['arch'], solids=solids, disc_life=life, birth_dust=budget, planets=keep, belts=bl, disc=disc)


def _reach(m, star, age):
    """Swallowing distance, au: 1.2 times the largest radius reached. PRIOR for tides."""
    peak = {'red_giant': star.radius, 'core_helium': 170 if m < 2.2 else star.radius, 'agb': max(star.radius, 170), 'white_dwarf': 260}.get(star.phase, star.radius)
    return 1.2 * peak * RSUN / AU


def _climate(rng, p, m, lum, rad, teff, age, life):
    a = p.a
    p.flux = lum / (a * a * math.sqrt(1 - p.e**2))
    if p.gas > 0 and age > life:
        ts = strip_time(rng, p, m)
        if ts < math.inf:
            left = 1 - smoothstep(math.log(ts) - 0.8, math.log(ts) + 0.8, math.log(age))
            env = p.gas * left if left > 1e-3 else 0.0
            solid = p.mass * (1 - p.gas); s = 1 - p.gas
            p.mass = solid / (1 - env) if env < 1 else solid
            k = (1 - env) / s
            p.iron, p.rock, p.water, p.gas = p.iron * k, p.rock * k, p.water * k, env
    if 0 < p.gas and p.mass * (1 - p.gas) < 0.9:                              # too light to hold hydrogen while warm
        k = 1 / (1 - p.gas); p.mass /= k; p.iron, p.rock, p.water, p.gas = p.iron * k, p.rock * k, p.water * k, 0.0
    solid = max(1 - p.gas, 1e-9)
    u = rng.u(S.AIR, p.index & 63, 0)
    t0 = t_equilibrium(lum, a, 0.0, p.e)
    r0 = core_radius(max(p.mass, 1e-7), min(p.iron / solid, 0.9), min(p.water / solid, 0.95))
    # Air on rock: kept when gravity beats starlight ("cosmic shoreline": lifetime flux ~ escape speed^4, PRIOR).
    v = 11.19 * math.sqrt(p.mass / r0)
    shore = (v / 11.19)**4 * 120 * m**0.9 / max(p.flux, 1e-9)
    if p.gas > 1e-3:
        p.air, p.pressure = ('H2 He' if p.kind in (GIANT, HOT) or p.gas > 0.3 else 'H2 He CH4' if t0 < 300 else 'H2 He H2O'), 0.0
        p.bond = clamp((0.34 if t0 < 250 else 0.25 if t0 < 800 else 0.10) + 0.12 * (u - 0.5), 0.03, 0.75)
    elif p.kind == 'embryo' or age < life + 5:
        p.air, p.pressure, p.bond = 'silicate vapour' if t0 > 1500 else 'none', 0.0, 0.1
    elif shore < 1.0:
        p.air = 'silicate vapour' if t0 > 1500 else 'none'
        p.pressure = 1e-5 if t0 > 1500 else 0.0; p.bond = 0.08 + 0.08 * u
    else:
        logp = clamp(1.1 * rng.n(S.AIR, p.index & 63, 1) + 0.9 * math.log10(max(p.mass, 1e-4)) + 0.4 * min(math.log10(shore), 3) - 0.2, -3, 2.6)
        if t0 > 300: p.air, logp = 'CO2 N2 SO2', logp + 1.2
        elif t0 > 230 and p.water > 5e-5 * solid: p.air = 'N2 CO2 H2O' if rng.u(S.AIR, p.index & 63, 2) > 0.25 else 'N2 O2 H2O'
        elif t0 > 90: p.air = 'CO2 N2'; logp -= 1.0
        else: p.air = 'N2 CH4'
        p.pressure = 10**logp
        p.bond = clamp(0.12 + 0.13 * max(logp + 0.5, 0) + 0.35 * (p.water > 0.02) + 0.1 * (u - 0.5), 0.05, 0.77)
    p.t_eq = t_equilibrium(lum, a, p.bond, p.e)
    p.t_int = t_internal(p.mass, p.gas, age)
    p.radius = radius(p.mass, min(p.iron / solid, 0.9), min(p.water / solid, 0.95), p.gas, p.flux, age, p.t_eq)
    p.density = 5.514 * p.mass / p.radius**3


def _spin(rng, p, m, age):
    """Birth spin, tidal braking, tilt. Rates in the planet frame; tilt is measured from the orbit's pole."""
    j = p.index & 63
    crit = math.sqrt(G * p.mass * MEARTH / (p.radius * REARTH)**3)           # rad/s, break-up
    big = p.gas > 0.05
    if big:   # 5-20 % of break-up when young; spin-up as it shrinks. Jupiter 0.30, Saturn 0.39 of break-up.
        w = crit * clamp(0.24 * 10**(0.18 * rng.n(S.SPIN, j, 0)), 0.05, 0.6)
        tilt = rayleigh(rng.u(S.SPIN, j, 1), math.radians(16)) if rng.u(S.SPIN, j, 2) < 0.8 or p.mass > 60 else math.acos(1 - 2 * rng.u(S.SPIN, j, 3))
        q = 1e5
    else:     # last giant impacts: any direction, up to 0.7 of break-up, then moons and tides brake it
        w = crit * clamp(0.30 * 10**(0.35 * rng.n(S.SPIN, j, 0)), 0.01, 0.8)
        c = 1 - 2 * rng.u(S.SPIN, j, 3)
        tilt = math.acos(c)
        q = 100
    # Tidal locking time: w a^6 I Q / (3 G M*^2 k2 R^5) with I = inertia m R^2 (Gladman et al. 1996 form).
    k2, inertia = (0.38, 0.25) if big else (0.3, 0.33)
    r = p.radius * REARTH; ms = m * MSUN
    t_lock = w * (p.a * AU)**6 * inertia * p.mass * MEARTH * q / (3 * G * ms * ms * k2 * r**3) / (1e6 * YEAR)
    n = 2 * math.pi / (p.period * DAY)
    p.locked = age > t_lock
    if p.locked:
        spin = n * (1 + 6 * p.e**2) if p.e < 0.2 or big else 1.5 * n         # pseudo-synchronous, or 3:2 for eccentric rock
        tilt = math.radians(0.05)
    else:
        left = 1 - age / t_lock
        spin = n + (w - n) * left
    p.spin_period = 2 * math.pi / spin / 3600; p.spin_rate = orbits.rate_word(p.spin_period * 3600)
    p.tilt, p.spin_az = tilt, _axis(rng, S.SPIN, j, 4)
    y = (spin / crit)**2
    p.oblate = min((0.65 if big else 1.0) * y, 0.35); p.j2 = min((0.165 if big else 0.32) * y, 0.1)


def roche_km(p, rho=0.9):
    return 2.456 * p.radius * REARTH / 1000 * (p.density / rho)**(1 / 3)


def _moons(rng, p, m, age, life):
    """Disc moons round giants, one impact moon round some rocky planets, captured strays. Rings inside the Roche limit."""
    j = p.index & 63; rp = p.radius * REARTH / 1000; hill = p.hill * AU / 1000
    sub = Rand(rng.key).child(S.MOON, j)
    moons = []
    stable = 0.40 * hill                                                     # prograde limit
    def add(k, mass, a, origin, water, e=0.003, inc=0.005):
        if a > stable or a < roche_km(p, 3.0) or mass <= 0: return
        rk = core_radius(mass, 0.15 if origin == 'disc' else 0.05, water) * REARTH / 1000
        period = 2 * math.pi * math.sqrt((a * 1000)**3 / (G * p.mass * MEARTH))
        ec = rayleigh(sub.u(2, k, 0), e)
        n = 2 * math.pi / period
        k2 = 0.03 * clamp((mass / 0.015)**0.6, 1e-3, 5)
        heat = 10.5 * k2 / 100 * (n * rk * 1000)**5 / G * ec**2 / (4 * math.pi * (rk * 1000)**2)      # 21/2 k2/Q (nR)^5/G e^2
        moons.append(Moon(index=k, mass=mass, radius=rk, density=5.514 * mass / (rk * 1000 / REARTH)**3, water=water, a=a, e=ec,
                          inc=rayleigh(sub.u(2, k, 1), inc) if origin != 'captured' else math.acos(1 - 2 * sub.u(2, k, 1)),
                          node=2 * math.pi * sub.u(2, k, 2), peri=2 * math.pi * sub.u(2, k, 3), phase0=int(sub.u(2, k, 4) * 2**64),
                          rate=orbits.rate_word(period), tidal_heat=min(heat, 50.0), origin=origin))
    # Moons outlive tides only when the planet spins faster than they orbit; close to the star the zone closes (Barnes & O'Brien 2002).
    if p.gas > 0.05 and p.mass > 8 and not p.locked:
        total = 10**(-3.85 + 0.30 * sub.n(1, 0, 0)) * p.mass                 # about 1e-4 of the planet
        n = 1 + poisson(sub.u(1, 0, 1), 3.2, 8)
        w = [10**(0.45 * sub.n(1, 1 + k, 0)) for k in range(n)]
        a = rp * (5.0 + 3 * sub.u(1, 0, 2))
        for k in range(n):
            hot = a < 12 * rp and p.mass > 200
            add(k, total * w[k] / sum(w), a, 'disc', 0.05 if hot and a < 8 * rp else clamp(0.25 + 0.3 * sub.u(1, 1 + k, 1), 0, 0.6) if p.a > 0.8 * snow_line(m) else 0.02)
            a *= (1.59 if sub.u(1, 1 + k, 2) < 0.45 else 1.45 + 0.9 * sub.u(1, 1 + k, 3))
        for k in range(poisson(sub.u(1, 0, 3), 1.5, 6)):
            add(16 + k, 10**(-6.5 + 1.2 * sub.n(1, 32 + k, 0)), hill * (0.12 + 0.25 * sub.u(1, 32 + k, 1)), 'captured', 0.4, e=0.25)
    elif p.gas < 0.05 and p.mass > 0.02 and age > life and p.embryos > 1 and sub.u(1, 0, 4) < 0.16:
        mass = p.mass * 10**(-2.1 + 0.45 * sub.n(1, 0, 5))
        # Tidal retreat from the Roche edge: a^(13/2) grows with time; Q/k2 = 100 for Earth's average.
        k2q = 0.03 * 10**(0.35 * sub.n(1, 0, 6)) * 0.35
        grow = 6.5 * 3 * k2q * mass * MEARTH * math.sqrt(G / (p.mass * MEARTH)) * (rp * 1000)**5 * max(age - life - 30, 0.01) * 1e6 * YEAR
        a = ((3.5 * rp * 1000)**6.5 + grow)**(1 / 6.5) / 1000
        add(0, mass, a, 'impact', 0.0, e=0.03, inc=0.06)
    elif p.gas < 0.05 and not p.locked and sub.u(1, 0, 7) < 0.25:
        for k in range(2): add(k, 10**(-8.5 + 0.6 * sub.n(1, 40 + k, 0)), rp * (2.8 + 5 * sub.u(1, 40 + k, 1)), 'captured', 0.0, e=0.005)
    p.moons = moons
    # Rings: every cold giant has faint ones; one in five holds a bright icy set (OURS: 1 of 4 here).
    if p.gas > 0.05 and p.mass > 10 and p.t_eq < 400:
        rho = 0.9 if p.t_eq < 150 else 2.5
        out = min(roche_km(p, rho * 0.6), 2.4 * rp)
        bright = sub.u(1, 0, 8) < 0.2
        tau = 10**((-0.1 + 0.3 * sub.n(1, 0, 9)) if bright else (-4.5 + 1.8 * sub.u(1, 0, 10)))
        inn = rp * (1.15 + 0.35 * sub.u(1, 0, 11))
        if out > inn * 1.05:
            p.ring = Ring(inn, out, tau, (0.95 if bright else 0.3) if p.t_eq < 150 else 0.0, 500 * tau * math.pi * (out**2 - inn**2) * 1e6)


# ---------------------------------------------------------------- disc and belts at one age

def gas_scale(r, lum, mnow):
    """Gas scale height, au: midplane T = 88 K r^-0.41 L^1/4 (fitted to our Monte Carlo), floor 8 K."""
    t = max(88 * max(lum, 1e-3)**0.25 * r**-0.41, 8)
    return math.sqrt(KB * t / MU / (G * mnow * MSUN / (r * AU))) * r


def disc_radius(m, dust):
    """mm radius, au: 2.10 + 0.49 log L_mm with 40 Mearth = 0.21 Jy at 1 Msun (DSHARP-era relation, READ in the notes)."""
    return 58 * (max(dust, 1e-3) / 40)**0.49


def _disc(rng, sysm, planets, m, feh, age, life, budget, lum):
    now = m * star_growth(m, age)
    n = lambda k: rng.n(S.DISC, 1, k)
    if age >= life:
        return Disc('none', 0, 0, 1, 1, 0, 0, 1, 10, 1.15, 1e-3, 1, 0, 1, 0, 0, 0, 0, 0, 0)
    env = m * 2**(-age / 0.10)
    phase = '0' if age < 0.15 else 'I' if age < 0.5 else 'flat' if age < 0.9 else 'II'
    left = age / life
    if left > 0.93 and phase == 'II': phase = 'transition'
    # Dust: grows with the infall, then drains (drift, planets) as (1 + t/0.9 Myr)^-0.75 with a last cut as the disc ends.
    locked = sum(p.mass * (1 - p.gas) for p in planets)
    grown = min(1.0, age / 0.12) * (1 - 2**(-(age + 0.05) / 0.10))
    dust = budget * grown * (1 + age / 0.9)**-0.75 * (1 - smoothstep(0.85, 1.0, left) * 0.98)
    dust = min(dust, max(budget - locked, 0.02 * budget))
    gas = 100 * 10**-clamp(feh, -1.5, 0.5) * budget * grown * (1 + age / 1.0)**-0.9 * (1 - smoothstep(0.9, 1, left))
    r_mm = disc_radius(m, 40 * m**1.5 * 10**(0.46 * n(0))) * 10**(0.12 * n(1))
    rc = clamp(1.35 * r_mm * min(1, (age / 0.4)**0.5 + 0.2), 4, 400)
    h1 = gas_scale(100, max(lum, 0.05), max(now, 0.05))
    alpha = 10**(-3.4 + 0.45 * n(2))
    st = 0.03                                                                # Stokes number of the millimetre grains at rc (OURS)
    h_mm = clamp(math.sqrt(alpha / (alpha + st)), 0.06, 1)
    mdot = 3e-8 * m**2 * 10**(0.35 * n(3)) * (1 + age / 1.0)**-1.1 if age > 0.5 else 0.5 * env / 0.1e6 * 0.35 + 3e-8 * m**2
    # Outbursts: seeded slots. Slot length by class; one burst at a drawn time, rise 1 yr, fade over decades.
    slot = 2400.0 if phase == '0' else 8000.0 if phase in ('I', 'flat') else 1.12e5
    years = age * 1e6; k = int(years // slot); boost = 1.0
    for s in (k - 1, k):
        if s < 0: continue
        dt = years - (s + rng.u(S.EVENT, s & 0xFFFFF, 1)) * slot
        if dt > 0:
            amp = 10**(1.0 + 1.6 * rng.u(S.EVENT, s & 0xFFFFF, 2)); fade = 10**(1.2 + 0.8 * rng.u(S.EVENT, s & 0xFFFFF, 3))
            boost += amp * (1 - math.exp(-dt / 1.0)) * math.exp(-dt / fade)
    r_in = 0.07 * math.sqrt(max(lum, 0.01))                                  # 1500 K dust edge, PRIOR
    d = Disc(phase, dust, gas, rc, r_in, 0.0, r_mm * min(1, (age / 0.4)**0.5 + 0.2), 1.0, h1, 1.25 if phase != '0' else 1.15, alpha, h_mm, mdot, boost,
             env, env * math.log(2) / 0.1e6, math.radians(30 + 90 * smoothstep(0.02, 0.7, age)), 0, 0, 0)
    if rng.u(S.DISC, 2, 0) < 0.15:                                           # a tilted inner disc throws shadows
        d.warp_r, d.warp_tilt, d.warp_az = 0.06 * rc * (0.5 + rng.u(S.DISC, 2, 1)), rayleigh(rng.u(S.DISC, 2, 2), math.radians(9)), _axis(rng, S.DISC, 2, 3)
    if phase == 'transition': d.cavity = rc * (0.25 + 0.4 * smoothstep(0.93, 1.0, left))
    if phase in ('0',): return d
    if sysm.get('companion'):                                                 # tidal truncation: outside at 0.8 of the stable limit, or a hole inside
        ab, eb, mu = sysm['companion']; s_, p_ = binary_limits(ab, eb, mu)
        if ab < 1: d.cavity = max(d.cavity, 1.05 * p_)
        elif 0.8 * s_ < 3 * rc: d.rc, d.r_mm = min(d.rc, max(0.3 * s_, 0.5)), min(d.r_mm, 0.5 * s_)
    # Gaps from planets: depth 1/(1 + 0.04 K), width 0.41 (q)^1/2 h^-3/4 alpha^-1/4 (Kanagawa et al. 2015, 2016).
    for p in planets:
        if p.a > 1.8 * rc or p.a < 3 * r_in or p.kind == 'embryo': continue
        q = p.mass / (max(now, 0.05) * MSUN_E); h = gas_scale(p.a, lum, max(now, 0.05)) / p.a
        kk = q * q * h**-5 / alpha
        depth = 1 / (1 + 0.04 * kk)
        width = 0.41 * math.sqrt(q) * h**-0.75 * alpha**-0.25 * p.a
        iso = 25 * (h / 0.05)**3 * max(now, 0.05)                             # pebble isolation mass, Mearth (Lambrechts et al. 2014, PRIOR)
        if depth < 0.93 or p.mass > iso:
            d.gaps.append((p.a, clamp(width, 1.2 * h * p.a, 0.6 * p.a), depth, 0.02 if p.mass > iso else max(depth * 0.7, 0.05), p.index))
        if q > 2e-4: d.spirals.append((p.index, p.a, p.phase0, p.rate, q))
        if p.gas > 0.3 and p.mass > 20 and age < life:
            d.planet_discs.append((p.index, 0.33 * p.hill, 1e-4 * p.mass * 0.3))
    # Rings without planets: seeded pressure bumps. Spacing 0.2-0.5 in ln r, mostly shallow.
    if phase != 'I' or rng.u(S.GAP, 0, 1) < 0.3:
        n_ring = poisson(rng.u(S.GAP, 0, 0), 2.6, 8); r = 10**(0.6 + 0.35 * rng.u(S.GAP, 0, 2))
        for k in range(n_ring):
            r *= math.exp(0.22 + 0.38 * rng.u(S.GAP, k + 1, 0))
            if r > 1.6 * rc: break
            if any(abs(math.log(r / g[0])) < 0.2 for g in d.gaps): continue
            depth = 1 - 0.97 * 10**(-1.5 * rng.u(S.GAP, k + 1, 1)); hr = gas_scale(r, lum, max(now, 0.05))
            d.gaps.append((r, hr * (0.7 + 0.8 * rng.u(S.GAP, k + 1, 2)), 1 - 0.25 * (1 - depth), depth, -1))
    d.gaps.sort()
    if phase == 'II' and rng.u(S.PATTERN, 0, 0) < 0.12:                      # a crescent, 2 of 18 in the bright sample
        r = d.gaps[-1][0] * 1.25 if d.gaps else 0.6 * rc
        omega = orbits.rate_word(kepler_days(r, m) * DAY)
        d.arcs.append((r, 1.1 * gas_scale(r, lum, m), 0.35 + 0.8 * rng.u(S.PATTERN, 0, 1), 10**(0.7 + 1.2 * rng.u(S.PATTERN, 0, 2)), int(rng.u(S.PATTERN, 0, 3) * 2**64), omega))
    return d


def _belts(rng, sysm, planets, m, feh, age, life, budget, lum):
    """Rocky belt just inside the first cold giant; icy belt outside the last planet; warm dust fed by both."""
    if age < life: return []
    big = [p for p in planets if p.kind in (GIANT, ICY) and p.a > 1]
    all_a = [p.a for p in planets]
    out = []
    z = lambda k: rng.n(S.BELT, 0, k)
    def belt(r, width, m0, ice, parent, k, planet=None):
        # Collisional grinding: M = M0 / (1 + t/tc). The dust share is set so 17 % of old Sun-like stars pass 5e-6 (OURS).
        tc = 250 * 10**(0.6 * rng.n(S.BELT, k, 5)) * (r / 40)**3.5 * (m0 / 1.0)**-1 * m**-1.2 if parent == 'icy' else 60 * (r / 3)**3.5 * (m0 / 1e-3)**-1
        dust = 2.2e-4 * m0 / (1 + (age - life) / max(tc, 1.0)) if parent == 'icy' else 2e-3 * m0 / (1 + (age - life) / max(tc, 1))
        kappa = 9.0                                                          # m2/kg of dust up to 1 cm, slope -3.5, smallest 1 um (DERIVED)
        sigma = kappa * dust * MEARTH / (2 * math.pi * r * width * AU * AU)
        frac = sigma * width / (2 * r) / 1.0                                 # light caught: covered part of the sky seen from the star
        h = clamp(0.045 * 10**(0.30 * rng.n(S.BELT, k, 0)), 0.003, 0.2)
        e = 0.0; peri = 0.0
        if planet is not None:                                               # secular forcing by the nearest planet
            e = clamp(1.25 * min(planet.a, r) / max(planet.a, r) * planet.e, 0, 0.3); peri = planet.peri + planet.node
        inc = planet.inc if planet is not None else rayleigh(rng.u(S.BELT, k, 1), 0.02)
        clump = 0.6 * rng.u(S.BELT, k, 2) if planet is not None and parent == 'icy' and planet.a < r < 2.2 * planet.a and rng.u(S.BELT, k, 3) < 0.3 else 0.0
        out.append(Belt(r=r, width=width, height=h, inc=inc, node=planet.node if planet else _axis(rng, S.BELT, k, 4), e=e, peri=peri, mass=dust,
                        tau=sigma, lum=min(frac, 8e-3), ice=ice, parent=parent, clump=clump, clump_planet=planet.index if clump else -1))
    last = max(all_a, default=1.0)
    left = max(budget - sysm['heavy'], 0.02 * budget)
    r = max(last * 1.45, 28 * m**0.3 * 10**(0.22 * z(0))) * (1 + 0.5 * rng.u(S.BELT, 0, 8))
    m0 = clamp(left * 0.06 * 10**(1.0 * z(1)), 1e-4, 100)
    # Its inner edge stays 10 % outside the last planet.
    belt(r, min(r * clamp(0.45 * 10**(0.22 * z(2)), 0.08, 1.2), 2 * (r - 1.10 * last) if last > 1 else 1e9), m0, 0.5, 'icy', 1, max((p for p in planets if p.a > 1), key=lambda p: p.a, default=None))
    first = min(big, key=lambda p: p.a, default=None)
    if first is not None and first.a > 1.5:
        inner = max([p.a for p in planets if p.a < first.a], default=0.1 * first.a)
        r = first.a * 0.53
        if r > inner * 1.25:
            belt(r, 0.25 * r, clamp(1e-3 * 10**(1.0 * z(3)), 1e-6, 0.3), 0.05, 'rocky', 2, first)
    return out


def generate(m, feh, age, key, companion=None):
    """The whole job: System for one star."""
    return at(mature(m, feh, key, companion), m, feh, key, age)


# ---------------------------------------------------------------- positions at a time

def positions(sysm: System, ticks: int, secular=None, years=0.0):
    """Heliocentric positions in au at an integer tick (1/16 s) since the epoch of `sysm`."""
    ps = sysm.planets
    if secular is not None: e, inc, node, peri = secular.at(years)
    out = []
    for i, p in enumerate(ps):
        el = (e[i], inc[i], node[i], peri[i]) if secular is not None else (p.e, p.inc, p.node, p.peri)
        out.append(orbits.position(p.a, *el, 2 * math.pi * orbits.phase(p.phase0, p.rate, ticks)))
    return out
