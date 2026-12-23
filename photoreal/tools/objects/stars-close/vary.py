"""Stars that change and stars in company: pulsation, orbits, eclipses, mass transfer, multiplicity, clusters.

Exact: Kepler orbits, Roche geometry, the stream as a ballistic path. Approximate: pulsation curves (few harmonics),
multiplicity draws, cluster profile.
"""
import numpy as np
from core import *
from star import Star
from shape import Roche, contact, binary_star, roche_lobe


# ---- pulsation: radius (over mean) and effective temperature at a phase; phase 0 is maximum visual light ----------------
def cepheid(period, phase):
    r0 = 10**(0.68 * np.log10(period) + 1.14)                                    # Milky Way period-radius, ABSTRACT
    x = 2 * np.pi * np.asarray(phase, float)
    amp = 0.055 * np.clip(period / 5.4, 0.6, 2)**0.3
    r = 1 + amp * (-np.cos(x - 2 * np.pi * 0.90) * 0.0 + np.sin(x - 0.45) + 0.10 * np.sin(2 * x - 0.6))
    t = 5950 * (period / 5.4)**-0.045 * (1 + 0.078 * (np.cos(x) + 0.36 * np.cos(2 * x - 0.45) + 0.14 * np.cos(3 * x - 0.9)))
    return r0 * r, t


def rr_lyrae(period, phase):
    x = 2 * np.pi * np.asarray(phase, float)
    r = 5.3 * (period / 0.55)**0.6 * (1 + 0.075 * np.sin(x - 0.6))
    t = 6500 * (1 + 0.095 * (np.cos(x) + 0.45 * np.cos(2 * x - 0.5) + 0.25 * np.cos(3 * x - 1.0)))
    return r, t


def mira(period, phase):
    x = 2 * np.pi * np.asarray(phase, float)
    r = 10**((np.log10(period) + 2.07 + 0.9 * np.log10(1.2)) / 1.94) * (1 - 0.14 * np.cos(x - 0.3))   # Vassiliadis & Wood relation
    return r, 2900 * (1 + 0.085 * np.cos(x))


def pulsating_star(kind, period, phase, mass, seed=1):
    r, t = {'cepheid': cepheid, 'rr_lyrae': rr_lyrae, 'mira': mira}[kind](period, phase)
    logg = np.log10(GSUN * mass / r**2)
    from evolve import State
    k = 'agb' if kind == 'mira' else 'core_helium'
    s = State(k, mass, float(r**2 * (t / TSUN)**4), float(r), float(t), float(logg), 0.5)
    return Star(mass, 100, seed=seed, state=s, feh=-1.2 if kind == 'rr_lyrae' else 0.0)


# ---- orbits --------------------------------------------------------------------------------------------------------------
def kepler(m_anom, e):
    m = np.remainder(np.asarray(m_anom, float) + np.pi, 2 * np.pi) - np.pi; x = m + 0.85 * e * np.sign(np.sin(m))
    for _ in range(12): x = x - (x - e * np.sin(x) - m) / (1 - e * np.cos(x))
    return x


def orbit(t, period, a, e=0.0, inc=np.pi / 2, node=0.0, peri=0.0, t0=0.0):
    """Relative position of the secondary at any time. Observer on +z."""
    x = kepler(2 * np.pi * (np.asarray(t, float) - t0) / period, e)
    px, py = a * (np.cos(x) - e), a * np.sqrt(1 - e * e) * np.sin(x)
    c, s = np.cos(peri), np.sin(peri); u, v = c * px - s * py, s * px + c * py
    cn, sn = np.cos(node), np.sin(node)
    return np.stack([cn * u - sn * v * np.cos(inc), sn * u + cn * v * np.cos(inc), v * np.sin(inc)], -1)


def period_days(a_rsun, m_total):
    return 2 * np.pi * np.sqrt((a_rsun * RSUN)**3 / (G * m_total * MSUN)) / DAY


def eclipse_flux(sep, r1, r2, i1, i2, front2, n=400):
    """Light of two spheres with limb-darkened intensity functions i1(mu), i2(mu); sep is the sky distance of their centres."""
    x = np.sqrt((np.arange(n) + 0.5) / n); ph = (np.arange(n) + 0.5) * 2 * np.pi / n
    X, Y = x[:, None] * np.cos(ph), x[:, None] * np.sin(ph); mu = np.sqrt(1 - X * X - Y * Y); da = np.pi / n**2
    hide1 = front2 & ((X * r1 - sep)**2 + (Y * r1)**2 < r2**2); hide2 = (not front2) & ((X * r2 + sep)**2 + (Y * r2)**2 < r1**2)
    return np.sum(i1(mu) * ~hide1) * da * r1**2 + np.sum(i2(mu) * ~hide2) * da * r2**2


def multiplicity(mass, seed):
    """Companions of a primary: list of (mass, period in days, eccentricity), close to wide, stable by spacing.
    Counts: Moe & Di Stefano 2017, 0.50 at 1, 1.28 at 4, 1.55 at 6.5, 1.8 at 12, 2.1 at 28 Msun. SECONDHAND."""
    mean = np.interp(np.log10(mass), np.log10([0.1, 0.4, 1, 4, 6.5, 12, 28]), [0.20, 0.33, 0.50, 1.28, 1.55, 1.8, 2.1])
    u = float(rand(seed, 1)); n, p, c = 0, np.exp(-mean), np.exp(-mean)
    while u > c and n < 5: n += 1; p *= mean / n; c += p
    draws = []
    for k in range(n):
        z = [float(rand(seed, 2, k, j)) for j in range(5)]
        g = np.sqrt(-2 * np.log(max(z[0], 1e-9))) * np.cos(2 * np.pi * z[1])
        draws.append((10**np.clip(5.03 + 2.28 * g if mass < 2 else 4.0 + 2.4 * g, 0.0, 9.5), z))   # Raghavan 2010 for Sun-like stars
    out = []; last = 0.0
    for p_d, z in sorted(draws, key=lambda x: x[0]):                               # from the inside out, each at least 6 times wider in period
        if p_d < 6 * last: p_d = last * (6 + 30 * z[4])
        out.append(((0.1 + 0.9 * z[2]) * mass, p_d, 0.0 if p_d < 10 else 0.9 * z[3]**0.8 * (1 - np.exp(-(np.log10(p_d) - 1) * 1.5)))); last = p_d
    return out


# ---- mass transfer --------------------------------------------------------------------------------------------------------
def stream(q, n=900, dt=0.0025):
    """Ballistic gas path from the inner Lagrange point, separation 1. The donor is at the origin, the gainer (mass q
    times the donor's) at x = 1. Rotating frame; two-stage steps. Exact in the limit of cold gas."""
    r = Roche(1 + q, q, 1.0, level=1.0)
    x = np.linspace(0.1, 0.9, 4000); p = np.zeros((4000, 3)); p[:, 0] = x
    pos = np.array([x[np.argmin(r.pot(p))] + 2e-3, 0, 0.0]); vel = np.array([0.02, 0, 0.0]); w = np.sqrt(1 + q); out = [pos.copy()]
    acc = lambda y, v: r.grad(y) + 2 * w * np.array([v[1], -v[0], 0])
    for _ in range(n):
        a = acc(pos, vel); m, mv = pos + 0.5 * dt * vel, vel + 0.5 * dt * a
        vel = vel + dt * acc(m, mv); pos = pos + dt * mv; out.append(pos.copy())
        if np.linalg.norm(pos - [1, 0, 0]) < 0.02: break
    return np.array(out)


# ---- clusters --------------------------------------------------------------------------------------------------------------
def cluster(n, half_mass_pc, seed, age_myr, feh=0.0):
    """Positions (pc) in a Plummer sphere and star states with a Kroupa mass function. Any star is addressable by index."""
    from evolve import evolve
    i = np.arange(n); u = [rand(seed, i, k) for k in range(4)]
    a = half_mass_pc / 1.305; r = a / np.sqrt(np.clip(u[0], 1e-6, 0.999)**(-2 / 3) - 1)
    z = 2 * u[1] - 1; ph = 2 * np.pi * u[2]; s = np.sqrt(1 - z * z)
    pos = r[:, None] * np.stack([s * np.cos(ph), s * np.sin(ph), z], -1)
    m = np.geomspace(0.1, 100, 4000); pdf = np.where(m < 0.5, m**-1.3 * 0.5**-1.0, m**-2.3); c = np.concatenate([[0], np.cumsum(0.5 * (pdf[1:] + pdf[:-1]) * np.diff(m))])
    mass = np.interp(u[3] * c[-1], c, m)
    st = [evolve(float(x), age_myr, feh) for x in mass]
    return pos, mass, st
