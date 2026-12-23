"""Planet radius, temperature and internal heat from mass, composition, starlight and age. APPROXIMATE.

Solid bodies: Seager et al. 2007 cold curves for iron, silicate and water (coefficients PRIOR), mixed by volume, then each
material is made less dense by one fixed factor set on real bodies (OURS): the curves are pure, high-pressure phases.
Thin envelopes: the Lopez & Fortney 2014 fit (coefficients PRIOR, scope confirmed SECONDHAND: 1-20 Mearth, 0.01-20 %).
Giants: a hydrogen-helium curve tied to Jupiter and Saturn (OURS), heavy elements by volume.
"""
import math
from core import *

#            m1 (Mearth) r1 (Rearth)  k1       k2      k3     inflate
IRON = (5.80, 2.52, -0.20949, 0.0804, 0.394, 1.015)
ROCK = (10.55, 3.90, -0.20945, 0.0799, 0.413, 1.036)
WATER = (5.52, 4.43, -0.20945, 0.0807, 0.375, 1.005)


def cold(m, mat):
    m1, r1, k1, k2, k3, f = mat
    x = m / m1
    return f * r1 * 10**(k1 + math.log10(x) / 3 - k2 * x**k3)


def core_radius(m, iron=0.325, water=0.0):
    """Rearth of a solid body of m Mearth; iron and water are mass fractions, the rest is silicate."""
    rock = 1 - iron - water
    loose = 1 + 0.055 / (1 + m / 0.2)            # low-pressure minerals and pores in small bodies, set on the Moon to Mars
    return loose * (iron * cold(m, IRON)**3 + rock * cold(m, ROCK)**3 + water * cold(m, WATER)**3)**(1 / 3)


def core_mass(r, iron=0.325, water=0.0):
    lo, hi = 1e-6, 1e3
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        if core_radius(mid, iron, water) < r: lo = mid
        else: hi = mid
    return math.sqrt(lo * hi)


# Pure H/He at 4.57 Gyr, weak starlight: log10(M/MJ) -> R / RJ(volume). Ends PRIOR; 0.3 and 1 set by Saturn and Jupiter.
_HHE = ((-2.0, 0.55), (-1.5, 0.69), (-1.0, 0.82), (-0.523, 0.930), (0.0, 1.030), (0.6, 1.08), (1.0, 1.04), (1.6, 0.88), (2.0, 0.90))


def hhe_radius(m):
    x = math.log10(m / MJUP)
    if x <= _HHE[0][0]: return _HHE[0][1] * RJUP_VOL
    for (a, ya), (b, yb) in zip(_HHE, _HHE[1:]):
        if x <= b:
            return (ya + (yb - ya) * (x - a) / (b - a)) * RJUP_VOL
    return _HHE[-1][1] * RJUP_VOL


def cooling(age_myr):
    """Radius of a hydrogen-rich giant over its value at 4.57 Gyr. PRIOR: 1.29 at 10 Myr, 1.11 at 100 Myr."""
    f = lambda t: 1 + 0.33 * (max(t, 0.3) / 10)**-0.32
    return f(age_myr) / f(4570)


def radius(m, iron, water, env, flux, age_myr, t_eq):
    """Transit radius, Rearth. m total mass in Mearth; iron and water are fractions of the solid part; env the H/He fraction;
    flux in Earth units."""
    solid = core_radius(m * (1 - env), iron, water)
    if env <= 1e-5:
        return solid
    thin = giant = None
    if env < 0.5:
        f = min(env, 0.2)
        gyr5 = clamp(age_myr, 100, 1.2e4) / 5000                              # the fit starts at 100 Myr
        r_env = 2.06 * clamp(m, 0.8, 60)**-0.21 * (f / 0.05)**0.59 * clamp(flux, 1e-3, 1000)**0.044 * gyr5**-0.18
        # Radiative skin above the convective zone, nine scale heights to the transit level, mu = 2.3.
        grav = G * m * MEARTH / ((solid + r_env) * REARTH)**2
        skin = 9 * KB * t_eq / (MU * grav) / REARTH
        thin = solid + r_env + min(skin, 1.0)
        # Boil-off: right after the gas disc goes, layers beyond about a fifth of the Bondi radius fly away (Owen & Wu 2016, PRIOR).
        bondi = G * m * MEARTH * MU / (2 * KB * max(t_eq, 30)) / REARTH
        thin = min(thin, max(1.2 * solid, 0.2 * bondi))
        thin = min(thin, 4.0 * solid)                                         # the fluffiest known planets
    if env > 0.2:
        cold_r = ((env * hhe_radius(m)**3) + (1 - env) * core_radius(m, iron, water)**3)**(1 / 3)
        hot = 0.45 * RJUP_VOL * smoothstep(1000, 2300, t_eq) * clamp((m / MJUP)**-0.3, 0.6, 1.5)   # hot Jupiters are swollen
        giant = cold_r * cooling(age_myr) + hot
    if thin is None: return giant
    if giant is None: return thin
    w = smoothstep(math.log(0.2), math.log(0.5), math.log(env))
    return math.exp(math.log(thin) * (1 - w) + math.log(giant) * w)


def t_internal(m, env, age_myr):
    """Effective temperature of the planet's own heat, K. Tied to Jupiter (99 K); slope in mass and age PRIOR."""
    t = max(age_myr, 0.3) / 4570
    x = m / MJUP
    if env > 1e-3:
        return 99 * (x**0.65 if x > 1 else x**0.35) * t**-0.35
    # Rock: Earth's 47 TW, radiogenic heat halving about every 2 Gyr with the leftover of formation.
    q = 0.0922 * m**0.46 * (0.35 + 0.65 * math.exp((4570 - age_myr) / 3000)) + 40 * math.exp(-age_myr / 15)
    return (q / SB)**0.25


def t_equilibrium(lum, a_au, bond, e=0.0):
    """Mean over the orbit and the whole sphere, K."""
    return 278.3 * (lum * (1 - bond) / math.sqrt(1 - e * e))**0.25 / math.sqrt(a_au)
