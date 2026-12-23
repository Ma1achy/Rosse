"""Dust density of a young disc, its envelope, a planet's own disc and debris belts, at any point. Lengths au, densities g/cm3.

One function, `dens`, returns (small grains, large grains). It is written the way a shader would be: a flat parameter array and
short lists, no grid. EXACT: vertical columns (closed form), infall streamlines. APPROXIMATE: gap, ring, arc and wake profiles.
"""
import math
import numpy as np
from numba import njit
from core import AU, MEARTH, G, MSUN

AUCM = AU * 100
NP = 40
(SIG_S, SIG_L, RC, GAM, RIN, CAV, CAVD, H100, FLARE, HL, RMM, WR, WT, WAZ, WWID, RENV, RHOENV, CC, CAVK, NOISE, ROUT, SEED, HP_Q, SHARP, LSMOOTH,
 KIND, WIND, CDUST) = range(28)


@njit(cache=True, inline='always')
def hash1(i, j, k, s):
    x = (i * 1664525 + 1013904223) & 0xFFFFFFFF; y = (j * 1664525 + 1013904223) & 0xFFFFFFFF; z = ((k + s * 7919) * 1664525 + 1013904223) & 0xFFFFFFFF
    x = (x + y * z) & 0xFFFFFFFF; y = (y + z * x) & 0xFFFFFFFF; z = (z + x * y) & 0xFFFFFFFF
    x ^= x >> 16; y ^= y >> 16; z ^= z >> 16
    x = (x + y * z) & 0xFFFFFFFF
    return x / 4294967296.0


@njit(cache=True)
def noise(u, v, w, wrap, s):
    """Value noise, periodic in v with period `wrap` cells. Mean 0, about +-1."""
    i, j, k = math.floor(u), math.floor(v), math.floor(w)
    a, b, c = u - i, v - j, w - k
    a = a*a*a*(a*(a*6 - 15) + 10); b = b*b*b*(b*(b*6 - 15) + 10); c = c*c*(3 - 2*c)
    j0, j1 = int(j) % wrap, (int(j) + 1) % wrap; i, k = int(i), int(k)
    o = 0.0
    for q in range(2):
        cw = c if q else 1 - c
        o += cw * ((1 - a) * ((1 - b) * hash1(i, j0, k + q, s) + b * hash1(i, j1, k + q, s)) + a * ((1 - b) * hash1(i + 1, j0, k + q, s) + b * hash1(i + 1, j1, k + q, s)))
    return 2 * o - 1


@njit(cache=True)
def sheared(r, phi, z, h, seed):
    """Turbulent texture stretched by shear into trailing arcs about 12 degrees from the circle: four octaves."""
    lr = math.log(r); t = 0.0; amp = 0.5; n = 6.0; m = 5
    for o in range(4):
        t += amp * noise(lr * n, (phi / (2 * math.pi) + lr * 0.75) * m, z / (2.5 * h * r) * (o + 1), m, seed + o)
        n *= 2.1; m *= 2; amp *= 0.62
    return t


@njit(cache=True)
def wake(r, rp, hp):
    """Azimuth of a planet's spiral wake minus the planet's (Rafikov 2002 form, Omega ~ r^-3/2, c ~ r^-1/4)."""
    x = r / rp; b = 0.25; a = 1.5
    f = x**(1 + b) * (1 / (1 + b) - 1 / (1 - a + b) * x**-a) - (1 / (1 + b) - 1 / (1 - a + b))
    return (-1.0 if r > rp else 1.0) * f / hp


@njit(cache=True)
def surface(P, GAP, SPI, ARC, r, phi):
    """(small column, large column, extra scale-height factor) at r, phi in the disc's own plane."""
    if r < P[RIN] * 0.75 or r > P[ROUT]: return 0.0, 0.0, 1.0
    x = r / P[RC]
    s = P[SIG_S] * x**-P[GAM] * math.exp(-x**(2 - P[GAM]))
    edge = math.exp(-(0.9 * P[RIN] / r)**24)                                  # sublimation front: nothing at all inside 0.75 of it
    s *= edge
    y = r / P[RMM]
    l = P[SIG_L] * x**-P[GAM] * edge / (1 + y**P[SHARP])
    if P[CAV] > 0:
        c = 1 / (1 + math.exp(-(r / P[CAV] - 1) / 0.055))
        s *= P[CAVD] + (1 - P[CAVD]) * c; l *= c * (1 + 1.2 * math.exp(-0.5 * ((r / P[CAV] - 1.12) / 0.09)**2)) + 1e-3 * P[CAVD]
    for g in range(GAP.shape[0]):
        r0, w, ds, dl = GAP[g, 0], GAP[g, 1], GAP[g, 2], GAP[g, 3]
        if r0 <= 0: continue
        d = (r - r0) / w
        if abs(d) < 6:
            q = math.exp(-0.5 * (abs(d) / 0.55)**3)                            # flat-bottomed, about w wide
            s *= 1 - (1 - ds) * q; l *= 1 - (1 - dl) * q
            l *= 1 + 0.9 * (1 - dl) * math.exp(-0.5 * ((d - 1.35) / 0.42)**2)   # grains stopped at the outer edge
    hh = 1.0
    for k in range(SPI.shape[0]):
        rp, pp, q, hp = SPI[k, 0], SPI[k, 1], SPI[k, 2], SPI[k, 3]
        if rp <= 0 or r < 0.12 * rp or r > 3.5 * rp: continue
        base = wake(r, rp, hp); th = q / hp**3                                  # planet mass over thermal mass
        amp = min(0.9 * math.sqrt(th), 2.2) * math.exp(-abs(math.log(r / rp)) * 0.9)
        # Strong waves shock and open up: the pitch grows with mass (Zhu et al. 2015), here by up to 1.6.
        base /= 1 + 0.6 * min(th / 3, 1.0)
        for arm in range(2):
            if arm == 1 and r > rp: break
            d = (phi - pp - base - arm * (2.6 + 0.3 * math.log(r / rp)) + 40 * math.pi) % (2 * math.pi) - math.pi
            d = abs(abs(d) - math.pi)
            f = amp * (1.0 if arm == 0 else 0.7 * min(th, 1.0)) * math.exp(-0.5 * (d / (0.16 + 0.8 * hp))**2)
            s *= 1 + f; l *= 1 + 0.25 * f; hh += 0.10 * f
    for k in range(ARC.shape[0]):
        r0, dr, half, con, p0 = ARC[k, 0], ARC[k, 1], ARC[k, 2], ARC[k, 3], ARC[k, 4]
        if r0 <= 0: continue
        d = (phi - p0 + 41 * math.pi) % (2 * math.pi) - math.pi
        f = math.exp(-0.5 * ((r - r0) / dr)**2 - 0.5 * (abs(d) / half)**2.5)
        l *= 1 + con * f; s *= 1 + 0.5 * f
    return s, l, hh


@njit(cache=True)
def tilt_at(P, r):
    if P[WR] <= 0 or P[WT] == 0: return 0.0
    t = (r / P[WR] - 1) / P[WWID]
    return P[WT] / (1 + math.exp(t)) if t < 40 else 0.0


@njit(cache=True)
def infall(P, r, mu):
    """Rotating infall (Ulrich 1976) with outflow cavities z = CAVK R^1.5 cut out."""
    rc = P[CC]; x = r / rc; mu = abs(mu)
    # Largest root m0 of m0^3 + (x - 1) m0 - x mu = 0 (the streamline's starting angle), by Newton from above.
    m0 = 1.0
    for _ in range(14):
        f = m0**3 + (x - 1) * m0 - x * mu; g = 3 * m0 * m0 + x - 1
        if abs(g) < 1e-9: break
        n = m0 - f / g
        if abs(n - m0) < 1e-7: m0 = n; break
        m0 = min(max(n, 0.0), 1.0) if n < 0 else n
    m0 = min(max(m0, 1e-5), 1.0)
    den = 1 + (3 * m0 * m0 - 1) / x
    v = P[RHOENV] * x**-1.5 / math.sqrt(1 + min(mu / m0, 1.0)) / max(den, 0.08)
    R = r * math.sqrt(max(1 - mu * mu, 0.0)); z = r * mu
    c = z / (P[CAVK] * R**1.5 + 1e-9)                                          # above 1 inside the cavity
    return v * (1 / (1 + c**10) + 2e-3) * math.exp(-(r / P[RENV])**2)


@njit(cache=True)
def dens(P, GAP, SPI, ARC, CPD, x, y, z):
    r = math.sqrt(x*x + y*y + z*z)
    if r < P[RIN] * 0.75 or r > P[ROUT]: return 0.0, 0.0
    env = infall(P, r, z / r) if P[RHOENV] > 0 else 0.0
    if env > 0 and P[NOISE] > 0:                                              # clumps and streamers in the falling gas, three octaves
        q = P[RENV] * 0.45; e = 0.0; a = 1.0
        for o in range(3):
            e += a * noise(x / q + 7.3 * o, y / q + 1.7, z / q + 3.1, 1 << 20, int(P[SEED]) + 50 + o); q *= 0.47; a *= 0.6
        env *= math.exp(4.0 * P[NOISE] * e - 0.6 * P[NOISE])
    t = tilt_at(P, r); torn = 1.0
    if t > 1e-5:                                                              # warp: turn about the line of nodes by a tilt that depends on r
        ca, sa = math.cos(P[WAZ]), math.sin(P[WAZ]); ct, st = math.cos(t), math.sin(t)
        u, v = x * ca + y * sa, -x * sa + y * ca
        v, z = v * ct + z * st, -v * st + z * ct
        x, y = u * ca - v * sa, u * sa + v * ca
        f = abs(2 * t / P[WT] - 1)
        if P[WT] > 0.15: torn = f**10 + 1e-7                                  # a strongly tilted centre tears free: the join is empty
    R = math.sqrt(x*x + y*y)
    h = P[H100] * (R / 100)**P[FLARE]
    if abs(z) > 7 * h: return env, 0.0
    phi = math.atan2(y, x)
    s, l, hh = surface(P, GAP, SPI, ARC, R, phi)
    h *= hh; s *= torn; l *= torn
    zz = z / h
    q = math.exp(-0.5 * zz * zz)
    if P[NOISE] > 0 and s > 0:
        q *= max(1 + P[NOISE] * (0.6 + 0.35 * abs(zz)) * sheared(R, phi, z, h / R, int(P[SEED])), 0.15)
    ds = s * q / (2.5066283 * h * AUCM)
    hl = h * P[HL]
    dl = l * math.exp(-0.5 * (z / hl)**2) / (2.5066283 * hl * AUCM) if abs(z) < 7 * hl else 0.0
    for k in range(CPD.shape[0]):                                             # a planet's own disc, flat in our plane
        a = CPD[k, 3]
        if a <= 0: continue
        dx, dy, dz = x - CPD[k, 0], y - CPD[k, 1], z - CPD[k, 2]
        rr = math.sqrt(dx*dx + dy*dy)
        if rr < 3 * a and abs(dz) < a:
            hc = 0.10 * rr * (rr / a)**0.15 + 1e-6
            c = CPD[k, 4] * (a / max(rr, 0.01 * a))**0.75 * math.exp(-(rr / a)**4) / (2.5066283 * hc * AUCM) * math.exp(-0.5 * (dz / hc)**2)
            ds += 0.2 * c; dl += 0.8 * c
    return ds + env, dl


@njit(cache=True)
def step_size(P, GAP, CPD, x, y, z, fine, thin):
    """Marching step: a fraction of the distance over which density can change. `thin` turns on the large-grain sheet."""
    R = math.sqrt(x*x + y*y); r = math.sqrt(R*R + z*z)
    h = P[H100] * (max(R, 0.3 * r) / 100)**P[FLARE]
    off = abs(z) + 0.0
    if P[WT] > 0 and r < P[WR] * (1 + 4 * P[WWID]): off = max(off - R * math.sin(P[WT]), 0.0)
    s = h + 0.5 * max(off - 3 * h, 0.0)
    if thin:
        hl = h * P[HL]; s = min(s, hl + 0.35 * max(off - 3 * hl, 0.0))
    s = min(s, 0.25 * r)
    if R < 3 * P[RIN]: s = min(s, 0.15 * P[RIN] + 0.4 * abs(R - P[RIN]))
    for k in range(CPD.shape[0]):
        a = CPD[k, 3]
        if a > 0:
            d = math.sqrt((x - CPD[k, 0])**2 + (y - CPD[k, 1])**2 + (z - CPD[k, 2])**2)
            s = min(s, 0.12 * d + 0.02 * a)
    return fine * s + 1e-5


def disc_params(dust_mearth, rc, r_in=0.07, gamma=1.0, h100=10.0, flare=1.2, h_mm=0.1, r_mm=None, f_large=0.99, cavity=0.0, cavity_depth=1e-3,
                warp=(0, 0, 0, 0.15), noise_amp=0.12, seed=1, gaps=(), spirals=(), arcs=(), planet_discs=(), envelope=0.0, env_radius=1500.0, cavity_angle=1.0,
                r_out=None, sharp=9.0):
    """Physical inputs to the arrays `dens` reads. Columns are normalised so the smooth disc holds dust_mearth."""
    P = np.zeros(NP)
    r_mm = r_mm or 0.75 * rc
    unit = dust_mearth * MEARTH * 1000 / (2 * math.pi * rc**2 * AUCM**2)
    P[SIG_S] = (1 - f_large) * unit * (2 - gamma)
    y = np.geomspace(r_in, 20 * rc, 4000); prof = (y / rc)**-gamma / (1 + (y / r_mm)**sharp)
    P[SIG_L] = f_large * unit * rc**2 / np.trapezoid(prof * y, y)
    P[RC], P[GAM], P[RIN], P[CAV], P[CAVD], P[H100], P[FLARE], P[HL], P[RMM] = rc, gamma, r_in, cavity, cavity_depth, h100, flare, h_mm, r_mm
    P[WR], P[WT], P[WAZ], P[WWID] = warp
    P[NOISE], P[SEED], P[SHARP] = noise_amp, seed, sharp
    P[ROUT] = r_out or (6 * rc if envelope <= 0 else env_radius * 2.5)
    if envelope > 0:                                                          # dust mass of the envelope, Mearth, inside env_radius
        P[CC] = rc; P[RENV] = env_radius; P[RHOENV] = 1.0
        P[CAVK] = env_radius**-0.5 / math.tan(cavity_angle / 2)                # full opening angle reached at the outer edge
        r = np.geomspace(0.02 * rc, 2.5 * env_radius, 160); mu = (np.arange(200) + 0.5) / 200
        rho = np.array([[infall(P, a, b) for b in mu] for a in r])
        mass = np.trapezoid(rho.mean(1) * 4 * math.pi * r**2, r) * AUCM**3
        P[RHOENV] = envelope * MEARTH * 1000 / mass
    A = lambda rows, n: np.array(rows, float).reshape(-1, n) if len(rows) else np.zeros((1, n))
    return P, A(gaps, 4), A(spirals, 4), A(arcs, 5), A(planet_discs, 5)


def from_record(s, texture=0.12, ticks=0):
    """Arrays for the disc inside a generated System."""
    from orbits import phase
    d = s.disc
    turn = lambda w, r: 2 * math.pi * phase(w, r, ticks)
    place = {p.index: p for p in s.planets}
    gaps = [(g[0], g[1], g[2], g[3]) for g in d.gaps]
    spirals, arcs, own = [], [], []
    for i, r, p0, rate, q in d.spirals:
        spirals.append((r, turn(p0, rate), q, d.h100 * (r / 100)**d.flare / r))
    for r, dr, half, con, p0, rate in d.arcs: arcs.append((r, dr, half, con, turn(p0, rate)))
    for i, a, m in d.planet_discs:
        p = place[i]; f = turn(p.phase0, p.rate)
        own.append((p.a * math.cos(f), p.a * math.sin(f), 0.0, a, m * MEARTH * 1000 / (2.5 * math.pi * a * a * AUCM**2)))
    return disc_params(d.dust, d.rc, d.r_in, d.gamma, d.h100, d.flare, d.h_mm, max(d.r_mm, 3 * d.r_in), cavity=d.cavity,
                       warp=(d.warp_r, d.warp_tilt, d.warp_az, 0.15), noise_amp=texture, seed=s.key & 0xFFFF, gaps=gaps, spirals=spirals, arcs=arcs,
                       planet_discs=own, envelope=d.envelope * MSUN / MEARTH * 0.01 if d.envelope > 1e-5 else 0.0, env_radius=max(1500.0, 8 * d.rc),
                       cavity_angle=max(d.cavity_angle, 0.3))
