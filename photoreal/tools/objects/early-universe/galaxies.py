"""One galaxy from its identity, the growth of its halo, and the time asked for.

This is a stand-in for the record that cloud/galaxy-census will own; that
branch did not exist when this was written. Replace `record` by the census
version and keep `History` as the hand-over: mass and growth rate at time t.

The central idea costs nothing at run time: stellar mass is a published
function of halo mass and redshift, and the star formation rate is its exact
time derivative along the halo's path. The two can never disagree, and neither
needs a history, only the halo's mass and growth rate at that moment.

Everything varies smoothly with time. Bursts and quasar episodes are seeded
bumps on the time axis, so any moment can be asked for directly.
"""
from __future__ import annotations
import numpy as np
import cosmology as co

U64 = np.uint64


def hash01(ids, lane):
    """Uniform number for each identity and lane."""
    with np.errstate(over="ignore"):
        h = np.asarray(ids, U64) + U64((lane * 0x9E3779B97F4A7C15 + 0x632BE59BD9B4E019) % 2**64)
        h = (h ^ (h >> U64(30))) * U64(0xBF58476D1CE4E5B9)
        h = (h ^ (h >> U64(27))) * U64(0x94D049BB133111EB)
        h = h ^ (h >> U64(31))
    return ((h >> U64(11)).astype(float) + 0.5) / 2**53


def normal(ids, lane):
    from scipy.special import ndtri
    return ndtri(hash01(ids, lane))


def identity(level, cell, seed):
    """64-bit name of a galaxy from the lattice address of its first patch."""
    with np.errstate(over="ignore"):
        h = np.full(len(cell), U64(seed), U64) * U64(0x9E3779B97F4A7C15) + np.asarray(level, U64)
        for c in np.asarray(cell, np.int64).T:
            h = (h ^ c.astype(U64)) + U64(0x9E3779B97F4A7C15)
            h = (h ^ (h >> U64(30))) * U64(0xBF58476D1CE4E5B9)
            h = h ^ (h >> U64(31))
    return h


def time_noise(ids, lane, t, tau):
    """Smooth unit-variance noise in time with correlation time tau (Gyr)."""
    x = np.asarray(t, float) / tau + hash01(ids, lane)
    k = np.floor(x)
    f = x - k
    w = f * f * f * (f * (6 * f - 15) + 10)
    a = normal(np.asarray(ids, U64) ^ (k.astype(np.int64).astype(U64) * U64(0xD6E8FEB86659FD93)), lane + 1)
    b = normal(np.asarray(ids, U64) ^ ((k + 1).astype(np.int64).astype(U64) * U64(0xD6E8FEB86659FD93)), lane + 1)
    return (a * (1 - w) + b * w) / np.sqrt((1 - w) ** 2 + w**2)


# --- stars from halo mass ---------------------------------------------------
RETURN = 0.41                         # gas given back by dying stars (Chabrier)


def _late(z):
    """Redshift for the halo-to-star link: held near 4, where its data end."""
    return z / (1 + (z / 4.5) ** 4) ** 0.25


def stellar_mass(Mh, z):
    """Mean stars in a halo: Moster, Naab & White 2013, held above z~4, with
    the extra efficiency that Webb's counts ask for above z~9."""
    q = _late(z) / (1 + _late(z))
    M1 = 10 ** (11.590 + 1.195 * q)
    N, beta, gam = 0.0351 - 0.0247 * q, 1.376 - 0.826 * q, 0.608 + 0.329 * q
    x = Mh / M1
    return 2 * N * Mh / (x**-beta + x**gam) * early_boost(z)


def star_formation(Mh, dMdt, z):
    """d(stellar mass)/dt along the path, Msun/yr, with gas return undone."""
    e = 1.01
    dm = (stellar_mass(Mh * e, z) - stellar_mass(Mh / e, z)) / (Mh * (e - 1 / e))
    h = 0.01 * (1 + z)
    zl = max(z - h, 0)
    dz = (stellar_mass(Mh, z + h) - stellar_mass(Mh, zl)) / (z + h - zl)
    dzdt = -(1 + z) * co.E(z) / (co.GYR * 1e9)
    return np.maximum(dm * dMdt + dz * dzdt, 0) / (1 - RETURN)


def mean_growth(M, z):
    """Mean halo growth, Msun/yr (Fakhouri, Ma & Boylan-Kolchin 2010)."""
    return 46.1 * (M / 1e12) ** 1.1 * (1 + 1.11 * z) * np.sqrt(co.OM * (1 + z) ** 3 + co.OL)


def early_boost(z):
    """Extra efficiency above z~9 that the counts from Webb ask for.
    A fitted stand-in, cause unknown (bursts, fewer dust grains, other stars)."""
    return 1 + 2.0 / (1 + np.exp(-(z - 11.0) / 1.0))


K_UV = 0.72e-28                       # SFR per L_nu(1500), Chabrier


def uv_magnitude(sfr):
    return -2.5 * np.log10(np.maximum(sfr, 1e-12) / K_UV) + 51.6


def obscured(Ms, z):
    """Share of young light hidden by dust, by stellar mass (form of
    Whitaker+ 2017), fading above z~5 as dust has had less time to form."""
    x = np.log10(np.maximum(Ms, 1.0)) - 0.12 * np.maximum(z - 4.0, 0)
    return 1 / (1 + 1.96e9 * np.exp(-2.277 * x))


def record(ids, Mh, dMdt, z, infall=None):
    """Drawn parameters of galaxies at one moment. Arrays in, dict out.

    Mh, dMdt: halo mass and growth (Msun, Msun/yr) at z. infall: redshift at
    which it became a satellite, NaN for the main galaxy of its halo."""
    ids = np.asarray(ids, U64)
    Mh = np.asarray(Mh, float)
    t = float(co.age(z))
    scatter = 10 ** (0.15 * normal(ids, 1))
    Ms = stellar_mass(Mh, z) * scatter
    # bursts: wider and faster in small, early galaxies
    early = 1 / (1 + np.exp(-(z - 6) / 1.5))
    small = np.clip((10.5 - np.log10(np.maximum(Ms, 1))) / 3, 0, 1)
    sb = 0.22 + 0.22 * early * (0.4 + 0.6 * small)
    tau = np.clip(0.04 * t, 0.01, 0.3)
    burst = sb * time_noise(ids, 10, t, 0.03 if z > 4 else 0.15)
    sfr = star_formation(Mh, dMdt, z) * scatter
    # gas given back by old stars keeps discs going when little falls in
    sfr = sfr + 2e-11 * (1 + min(z, 2)) * Ms * (Ms > 1e7)
    sfr = sfr * 10 ** (burst - np.log(10) / 2 * sb**2)
    # quiet: the halo passes a personal mass above which gas stays hot
    Mq = 10 ** (12.05 + 0.33 * normal(ids, 2) + 0.16 * min(z, 6))
    over = np.log(Mh / Mq) / 0.35
    quiet = 1 / (1 + np.exp(-4 * (over - 0.7)))
    if infall is not None:
        zi = np.where(np.isnan(infall), z, infall)
        wait = (2.5 + 3.0 * hash01(ids, 3)) * (1 + zi) ** -1.0 * np.clip(Ms / 10**9.5, .3, 3) ** 0.2
        since = t - co.age(zi)
        quiet = np.where(np.isnan(infall), quiet, np.maximum(quiet, 1 / (1 + np.exp(-6 * (since / wait - 1.2)))))
    sfr = sfr * (1 - quiet) + 1e-3 * Ms / 1e9 * quiet * 0.3
    # size: rest-optical half-light radius, kpc
    re = 8.9 * (1 + z) ** -0.75 * (np.maximum(Ms, 1) / 5e10) ** 0.215 * 10 ** (0.18 * normal(ids, 4))
    req = 5.6 * (1 + z) ** -1.48 * (np.maximum(Ms, 1) / 5e10) ** 0.6 * 10 ** (0.12 * normal(ids, 4))
    re = np.exp((1 - quiet) * np.log(re) + quiet * np.log(np.clip(req, 0.2, 40)))
    # molecular gas share (Tacconi+ 2018), held above z = 3.6 where it is unmeasured
    l1z = np.log10(1 + min(z, 3.57))
    mu = 10 ** (0.12 - 3.62 * (l1z - 0.66) ** 2 - 0.35 * (np.log10(np.maximum(Ms, 1e6)) - 10.7) + 0.5 * burst)
    mu *= 1 - 0.95 * quiet
    # order: rotation against random motion decides clumps, thickness, bars, arms
    vrot = 1.2 * co.v200(Mh, z)
    sig = 10 + 10 * min(z, 5)
    order = vrot / sig
    settled = 1 / (1 + np.exp(-(np.log(order) - np.log(4.5)) / 0.28))
    clumpy = (1 - quiet) * np.clip(mu / (1 + mu) * 1.6, 0, 1) * (1 - 0.75 * settled)
    fobs = obscured(Ms, z) * (1 - quiet)
    # tilt of the personal dust column
    auv = np.minimum(-2.5 * np.log10(1 - np.minimum(fobs, 0.9995)) * 10 ** (0.15 * normal(ids, 5)), 7)
    muv = uv_magnitude(sfr)
    bh = 10 ** (np.log10(np.maximum(Ms, 1)) - 3.0 + 0.45 * normal(ids, 6) + 0.10 * min(z, 7))
    # accretion: seeded episodes; the Eddington share is a steep lognormal in time
    ledd = 10 ** (-2.3 + 0.16 * min(z, 7) + 0.75 * time_noise(ids, 20, t, 0.015))
    ledd = np.minimum(ledd, 2.0) * (1 - 0.8 * quiet * (z < 2))
    lagn = 1.26e38 * bh * ledd
    # compact red phase: a dense cocoon, one spell in a galaxy's early life
    lnt = np.log(t / 0.80) / 0.42
    red = (hash01(ids, 7) < 0.03 * np.exp(-0.5 * lnt**2)) & (Ms > 10**7.5) & (Ms < 10**10.3)
    u = hash01(ids, 8)
    bar = (settled > 0.5) & (u < 0.55 * np.clip((settled - 0.5) * 2, 0, 1) * (1 - 0.5 * mu / (1 + mu))) & (Ms > 1e9)
    arms = (settled > 0.35) & (quiet < 0.5) & (Ms > 10**8.8)
    return dict(id=ids, z=np.full(len(ids), z), t=t, Mh=Mh, dMdt=np.asarray(dMdt, float), Ms=Ms, sfr=sfr,
                quiet=quiet, re=re, mu=mu, vrot=vrot, sigma=sig, order=order, settled=settled,
                clumpy=clumpy, auv=auv, muv=muv, muv_seen=muv + auv, bh=bh, lagn=lagn, red=red,
                bar=bar, arms=arms, fobs=fobs,
                thick=np.clip(0.9 / order, 0.08, 0.6), face=2 * hash01(ids, 30) - 1,
                node=2 * np.pi * hash01(ids, 31), roll=2 * np.pi * hash01(ids, 32))
