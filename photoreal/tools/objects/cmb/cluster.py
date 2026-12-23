"""Hot gas in clusters, and the marks it leaves on the background.

Thermal effect: photons gain energy from hot electrons, so the sky behind a
cluster is darker below 217 GHz and brighter above. Kinetic effect: the bulk
motion of the gas shifts the temperature at every frequency alike.
EXACT: spectral shape without relativistic terms. APPROXIMATE: the universal
pressure profile (Arnaud+ 2010), density from it and a mean temperature profile;
lumps, merger and shock are procedural.
"""
from __future__ import annotations
import numpy as np
from numba import njit, prange
import background as bg
from foreground import fbm

SIGT_MPC = 6.6524587e-25 * 3.0856776e24
MEC2 = 510.99895                       # keV


def sz_shape(ghz):
    """dT_CMB / T_CMB per unit y."""
    x = 0.0479924 * np.asarray(ghz, float) / bg.T0
    return x / np.tanh(x / 2) - 4


def sz_null():
    from scipy.optimize import brentq
    return brentq(sz_shape, 150, 300)


def e_z(z):
    return np.sqrt(bg.OM * (1 + z) ** 3 + bg.OR * (1 + z) ** 4 + bg.OL)


def r500(m, z):
    rc = 2.77536627e11 * bg.H**2 * e_z(z) ** 2
    return (3 * m / (4 * np.pi * 500 * rc)) ** (1 / 3)


def p500(m, z):
    h70 = bg.H / 0.7
    return 1.65e-3 * e_z(z) ** (8 / 3) * (m / (3e14 / h70)) ** (2 / 3 + 0.12) * h70**2     # keV/cm^3


@njit(inline="always", fastmath=True)
def upp(x):
    cx = 1.177 * x
    return 8.403 / (cx**0.3081 * (1 + cx**1.0510) ** ((5.4905 - 0.3081) / 1.0510))


def y_profile(theta, m, z):
    """y along a line at angle theta (radians) for the round profile."""
    r5 = r500(m, z)
    b = np.maximum(np.asarray(theta) * bg.chi(z) / (1 + z) / r5, 1e-3)
    l = np.concatenate([[0], np.geomspace(1e-3, 6, 220)])
    x = np.sqrt(b[..., None] ** 2 + l**2)
    return 2 * np.trapezoid(np.where(x < 6, upp(x), 0), l, axis=-1) * r5 * p500(m, z) * SIGT_MPC / MEC2


@njit(parallel=True, fastmath=True)
def _march(X, Y, C, sh, seed, n, zmax):
    """C rows: x, y, z, radius (Mpc), pressure, axis ratio, angle, vz/c. Returns y, tau v/c, n^2, tau."""
    H, W = X.shape
    out = np.zeros((H, W, 4))
    dz = 2 * zmax / n
    for j in prange(H):
        for i in range(W):
            for q in range(n):
                x, y, z = X[j, i], Y[j, i], -zmax + (q + 0.5) * dz
                w = [0.10 * fbm(x * 1.6 + o, y * 1.6, z * 1.6 - o, seed + 3 * o, 6.0, 0.6) for o in (1, 2, 3)]
                t = fbm(x * 4 + 5, y * 4, z * 4, seed + 31, 7.0, 0.68)
                for c in range(len(C)):
                    ca, sa = np.cos(C[c, 6]), np.sin(C[c, 6])
                    ux, uy, uz = x + w[0] - C[c, 0], y + w[1] - C[c, 1], z + w[2] - C[c, 2]
                    a, b = ca * ux + sa * uy, (-sa * ux + ca * uy) / C[c, 5]
                    r = np.sqrt(a * a + b * b + uz * uz) / C[c, 3]
                    if r > 5:
                        continue
                    r = np.sqrt(r * r + 0.0016)
                    p = C[c, 4] * upp(r) * np.exp(0.16 * t * min(1.0, r * 4 + 0.3))
                    kT = 9.5 * (C[c, 3] / 1.2) ** 2 * 1.35 * (r / 0.045 + 0.45) / (r / 0.045 + 1) / (1 + (r / 0.6) ** 2) ** 0.45
                    if sh[5] > 0 and c == 0:
                        # bow shock: a cap whose near side is squeezed and heated
                        sx, sy, sz = x + 0.4 * w[0] - sh[0], y + 0.4 * w[1] - sh[1], z + 0.4 * w[2]
                        rs = np.sqrt(sx * sx + sy * sy + sz * sz)
                        mu = (sx * sh[2] + sy * sh[3]) / max(rs, 1e-6)
                        e = (sh[4] - rs) / 0.18
                        if mu > 0 and 0 < e < 6:
                            f = np.exp(-e) * min(1.0, e / 0.05) * mu**6
                            p *= 1 + sh[5] * f
                            kT *= 1 + 0.45 * sh[5] * f
                    ne = p / kT
                    out[j, i, 0] += p * dz
                    out[j, i, 1] += ne * dz * C[c, 7]
                    out[j, i, 2] += ne * ne * np.sqrt(kT) * dz
                    out[j, i, 3] += ne * dz
    out[..., 0] *= SIGT_MPC / MEC2
    out[..., 1] *= SIGT_MPC
    out[..., 3] *= SIGT_MPC
    return out


def merger(theta_x, theta_y, z=0.3, m=(1.1e15, 3.2e14), seed=11, n=140):
    """Two clusters just after passing through each other."""
    d = float(bg.chi(z)) / (1 + z)
    R = [r500(v, z) for v in m]
    P = [p500(v, z) for v in m]
    C = np.array([[-0.10, 0.03, 0.0, R[0], P[0], 0.80, 0.35, 0.0020],
                  [0.62, 0.26, 0.10, R[1], P[1] * 1.3, 0.7, 0.4, -0.0075]])
    sh = np.array([0.30, 0.13, 0.92, 0.39, 0.62, 2.6])
    return _march(theta_x * d, theta_y * d, C, sh, seed, n, 3.6)
