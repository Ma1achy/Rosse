"""The expanding background: distances, time, growth, the matter power
spectrum, halo counts, and the temperature and ionisation of the gas.

Units: comoving Mpc (no h), solar masses, Gyr, K. Flat LCDM, Planck 2018.
EXACT to quadrature: E(z), ages, distances, sigma(M).
APPROXIMATE: Eisenstein & Hu (1998) transfer function (a few per cent),
single growth factor for all matter (fails for baryons above z~150),
Peebles three-level recombination (a few per cent of x_e).
"""
from __future__ import annotations
import numpy as np

H = 0.6766
OM = 0.3111
OB = 0.0490
NS = 0.9665
S8 = 0.8102
T0 = 2.7255
OR = 4.15e-5 / H**2 * 1.0            # photons + three light neutrinos
OL = 1.0 - OM - OR
C = 299792.458                        # km/s
H0 = 100 * H
DH = C / H0                           # Mpc
GYR = 977.792 / H0                    # 1/H0 in Gyr
RHO = 2.77536627e11 * H * H * OM      # mean matter, Msun / cMpc^3
FB = OB / OM
DELTA_C = 1.686
YP = 0.245


def E(z):
    a1 = 1 + np.asarray(z, float)
    return np.sqrt(OM * a1**3 + OR * a1**4 + OL)


# One table in ln(1+z) serves every distance and time.
_L = np.linspace(0, np.log(1e6), 40001)
_Z = np.expm1(_L)
_dl = _L[1] - _L[0]


def _cum(f):
    out = np.zeros_like(f)
    out[1:] = np.cumsum((f[1:] + f[:-1]) * 0.5 * _dl)
    return out


_chi = DH * _cum((1 + _Z) / E(_Z))
_look = GYR * _cum(1 / E(_Z))
# Above the table the universe is pure radiation: t = 1/(2H).
_age_end = GYR / (2 * E(_Z[-1]))
_age = _look[-1] - _look + _age_end
AGE = float(_age[0])


def comoving(z):
    """Line-of-sight comoving distance, cMpc."""
    return np.interp(np.log1p(z), _L, _chi)


def z_at_comoving(d):
    return np.expm1(np.interp(d, _chi, _L))


def age(z):
    """Cosmic time since the start, Gyr."""
    return np.exp(np.interp(np.log1p(z), _L, np.log(_age)))


def z_at_age(t):
    return np.expm1(np.interp(np.log(t), np.log(_age[::-1]), _L[::-1]))


def angular_distance(z):
    return comoving(z) / (1 + np.asarray(z, float))


def luminosity_distance(z):
    return comoving(z) * (1 + np.asarray(z, float))


# --- linear growth ----------------------------------------------------------
# ODE for D(ln a) with radiation, started on the Meszaros solution.
def _growth():
    n = 6000
    x = np.linspace(np.log(1e-5), 0, n)
    h = x[1] - x[0]

    def rhs(x, y):
        a = np.exp(x)
        e2 = OM * a**-3 + OR * a**-4 + OL
        dln = (-3 * OM * a**-3 - 4 * OR * a**-4) / (2 * e2)
        return np.array([y[1], -(2 + dln) * y[1] + 1.5 * OM * a**-3 / e2 * y[0]])

    aeq = OR / OM
    s = np.exp(x[0]) / aeq
    y = np.array([1 + 1.5 * s, 1.5 * s])
    out = np.empty((n, 2))
    out[0] = y
    for i in range(1, n):
        t = x[i - 1]
        k1 = rhs(t, y)
        k2 = rhs(t + h / 2, y + h / 2 * k1)
        k3 = rhs(t + h / 2, y + h / 2 * k2)
        k4 = rhs(t + h, y + h * k3)
        y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out[i] = y
    return x, out[:, 0] / out[-1, 0], out[:, 1] / out[:, 0]


_GX, _GD, _GF = _growth()


def growth(z):
    """D, one today."""
    return np.exp(np.interp(-np.log1p(z), _GX, np.log(_GD)))


def growth_rate(z):
    """f = dlnD/dlna."""
    return np.interp(-np.log1p(z), _GX, _GF)


def z_at_growth(D):
    return np.expm1(-np.interp(np.log(D), np.log(_GD), _GX))


def growth2(z):
    """Second-order growth, D2 = -(3/7) D^2 Om^(-1/143) (Bouchet+ 1995)."""
    a1 = 1 + np.asarray(z, float)
    om = OM * a1**3 / E(z) ** 2
    return -3 / 7 * growth(z) ** 2 * om ** (-1 / 143)


# --- power spectrum: Eisenstein & Hu 1998 with wiggles -----------------------
def transfer(k):
    k = np.maximum(np.asarray(k, float), 1e-12)      # 1/Mpc
    t27 = T0 / 2.7
    om, ob = OM * H * H, OB * H * H
    zeq = 2.5e4 * om * t27**-4
    keq = 0.0746 * om * t27**-2
    b1 = 0.313 * om**-0.419 * (1 + 0.607 * om**0.674)
    b2 = 0.238 * om**0.223
    zd = 1291 * om**0.251 / (1 + 0.659 * om**0.828) * (1 + b1 * ob**b2)
    R = lambda z: 31.5 * ob * t27**-4 * (1e3 / z)
    rd, req = R(zd), R(zeq)
    s = 2 / (3 * keq) * np.sqrt(6 / req) * np.log(
        (np.sqrt(1 + rd) + np.sqrt(rd + req)) / (1 + np.sqrt(req)))
    ks = 1.6 * ob**0.52 * om**0.73 * (1 + (10.4 * om) ** -0.95)
    q = k / (13.41 * keq)
    fb, fc = OB / OM, 1 - OB / OM
    a1 = (46.9 * om) ** 0.670 * (1 + (32.1 * om) ** -0.532)
    a2 = (12.0 * om) ** 0.424 * (1 + (45.0 * om) ** -0.582)
    ac = a1**-fb * a2 ** (-(fb**3))
    bb1 = 0.944 / (1 + (458 * om) ** -0.708)
    bb2 = (0.395 * om) ** -0.0266
    bc = 1 / (1 + bb1 * (fc**bb2 - 1))

    def t0(ac, bc):
        cc = 14.2 / ac + 386 / (1 + 69.9 * q**1.08)
        ln = np.log(np.e + 1.8 * bc * q)
        return ln / (ln + cc * q * q)

    f = 1 / (1 + (k * s / 5.4) ** 4)
    tc = f * t0(1, bc) + (1 - f) * t0(ac, bc)
    y = (1 + zeq) / (1 + zd)
    sq = np.sqrt(1 + y)
    G = y * (-6 * sq + (2 + 3 * y) * np.log((sq + 1) / (sq - 1)))
    ab = 2.07 * keq * s * (1 + rd) ** -0.75 * G
    bnode = 8.41 * om**0.435
    bbb = 0.5 + fb + (3 - 2 * fb) * np.sqrt((17.2 * om) ** 2 + 1)
    st = s / (1 + (bnode / (k * s)) ** 3) ** (1 / 3)
    x = k * st
    j0 = np.sinc(x / np.pi)
    tb = (t0(1, 1) / (1 + (k * s / 5.2) ** 2)
          + ab / (1 + (bbb / (k * s)) ** 3) * np.exp(-((k / ks) ** 1.4))) * j0
    return fb * tb + fc * tc


SOUND_HORIZON = 147.1

_LK = np.linspace(np.log(1e-5), np.log(1e4), 8192)
_K = np.exp(_LK)
_P0 = _K**NS * transfer(_K) ** 2


def _tophat(x):
    x = np.maximum(x, 1e-4)
    return np.where(x < 0.02, 1 - x * x / 10, 3 * (np.sin(x) - x * np.cos(x)) / x**3)


def _sig(R):
    return np.sqrt(np.trapezoid(_P0 * _tophat(_K * R) ** 2 * _K**3, _LK) / (2 * np.pi**2))


_AMP = (S8 / _sig(8 / H)) ** 2


def power(k):
    """Linear matter power today, cMpc^3."""
    return _AMP * np.exp(np.interp(np.log(np.maximum(k, 1e-12)), _LK, np.log(_P0)))


_LR = np.linspace(np.log(3e-4), np.log(200), 400)
_SR = np.sqrt(_AMP) * np.array([_sig(r) for r in np.exp(_LR)])


def lagrangian_radius(M):
    return (3 * np.asarray(M, float) / (4 * np.pi * RHO)) ** (1 / 3)


def mass_in(R):
    return 4 * np.pi / 3 * RHO * np.asarray(R, float) ** 3


def sigma_r(R):
    return np.exp(np.interp(np.log(R), _LR, np.log(_SR)))


def sigma(M):
    """rms linear fluctuation today in a sphere holding M."""
    return sigma_r(lagrangian_radius(M))


# --- halo counts (published fits, used as the yardstick) ----------------------
def _dlns(M):
    return -(np.log(sigma(M * 1.05)) - np.log(sigma(M / 1.05))) / (2 * np.log(1.05))


def hmf_st(M, z):
    """Sheth & Tormen 1999/2002, dn/dlnM per cMpc^3."""
    nu = DELTA_C / (sigma(M) * growth(z))
    a, p, A = 0.707, 0.3, 0.3222
    f = A * np.sqrt(2 * a / np.pi) * (1 + (a * nu * nu) ** -p) * nu * np.exp(-a * nu * nu / 2)
    return RHO / M * f * _dlns(M)


def hmf_tinker(M, z):
    """Tinker+ 2008, Delta = 200 mean. Calibrated for z < 2.5."""
    s = sigma(M) * growth(z)
    zz = min(z, 3.0)
    A = 0.186 * (1 + zz) ** -0.14
    a = 1.47 * (1 + zz) ** -0.06
    al = 10 ** (-((0.75 / np.log10(200 / 75)) ** 1.2))
    b = 2.57 * (1 + zz) ** -al
    f = A * ((s / b) ** -a + 1) * np.exp(-1.19 / s**2)
    return RHO / M * f * _dlns(M)


def bias_tinker(M, z):
    nu = DELTA_C / (sigma(M) * growth(z))
    y = np.log10(200)
    x = np.exp(-((4 / y) ** 4))
    A, a = 1 + 0.24 * y * x, 0.44 * y - 0.88
    Cc = 0.019 + 0.107 * y + 0.19 * x
    return 1 - A * nu**a / (nu**a + DELTA_C**a) + 0.183 * nu**1.5 + Cc * nu**2.4


# --- one halo -----------------------------------------------------------------
G = 4.30091e-9                        # Mpc (km/s)^2 / Msun


def r200(M, z):
    """Radius holding 200 times the mean density then, proper Mpc."""
    return (3 * M / (800 * np.pi * RHO * (1 + z) ** 3)) ** (1 / 3)


def v200(M, z):
    return np.sqrt(G * M / r200(M, z))


def t_virial(M, z, mu=0.59):
    return mu * 1.6726e-27 * (v200(M, z) * 1e3) ** 2 / (2 * 1.380649e-23)


# --- gas: recombination, cooling --------------------------------------------
NH0 = 1.123e-5 * OB * H * H * (1 - YP)           # hydrogen per cm^3 today


def t_cmb(z):
    return T0 * (1 + np.asarray(z, float))


def _recombine():
    """Peebles' three-level atom with the matter temperature alongside."""
    zs = np.linspace(1700, 10, 60001)
    lnx = None
    x = np.empty_like(zs)
    tm = np.empty_like(zs)
    eps = 157887.0                                  # Rydberg / k
    lam2 = 8.2246
    X, T = None, t_cmb(zs[0])
    fhe = YP / (4 * (1 - YP))
    for i, z in enumerate(zs):
        Tr = t_cmb(z)
        nh = NH0 * (1 + z) ** 3
        Hz = H0 * E(z) / 3.0857e19                 # 1/s
        saha = (2.4146e15 * Tr**1.5) * np.exp(-eps / Tr) / nh
        xs = (-saha + np.sqrt(saha * saha + 4 * saha)) / 2
        if X is None or xs > 0.985:
            X = xs
            T = Tr
        else:
            dz = zs[i - 1] - z
            dt = dz / ((1 + z) * Hz)
            t4 = T / 1e4
            al = 1.125e-13 * 4.309 * t4**-0.6166 / (1 + 0.6703 * t4**0.53)
            t4r = Tr / 1e4
            alr = 1.125e-13 * 4.309 * t4r**-0.6166 / (1 + 0.6703 * t4r**0.53)
            be = alr * 2.4146e15 * Tr**1.5 * np.exp(-eps / 4 / Tr)
            n1 = max(1 - X, 1e-9) * nh
            K = (1.21567e-5) ** 3 / (8 * np.pi * Hz)
            CP = (1 + K * lam2 * n1) / (1 + K * (lam2 + be) * n1)
            up = be * np.exp(-0.75 * eps / Tr)
            # implicit in X for stability: X' = C (up (1-X) - al nh X^2)
            a, b, c = dt * CP * al * nh, 1 + dt * CP * up, X + dt * CP * up
            X = (-b + np.sqrt(b * b + 4 * a * c)) / (2 * a)
            gam = 8 * 6.6524e-25 * 7.5657e-15 * Tr**4 / (3 * 9.1094e-28 * 2.99792e10)
            gam *= X / (1 + fhe + X)
            T = (T + dt * gam * Tr) / (1 + dt * (gam + 2 * Hz))
        x[i], tm[i] = X, T
    return zs[::-1], x[::-1], tm[::-1]


_XZ, _XE, _TM = _recombine()


def free_electrons(z):
    """Relic x_e with no stars: recombination only."""
    return np.interp(z, _XZ, _XE)


def t_gas(z):
    """Gas temperature with no stars, K."""
    z = np.asarray(z, float)
    t = np.interp(z, _XZ, _TM)
    return np.where(z > _XZ[-1], t_cmb(z), np.where(z < 10, _TM[0] * ((1 + z) / 11) ** 2, t))
