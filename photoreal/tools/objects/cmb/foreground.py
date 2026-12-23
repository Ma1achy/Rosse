"""A galaxy in front of the microwave sky, seen from inside its disc.

A small stand-in for the engine's own galaxy, so the sheets can show the sky
through a disc. In the renderer these four emissions belong in the one march, from
the gas, dust and cosmic-ray fields already there. Spectra are the published
shapes; brightness is tied to all-sky averages known from surveys (PRIOR).
APPROXIMATE throughout; geometry is a stand-in, not a model of the Milky Way.
"""
from __future__ import annotations
import numpy as np
from numba import njit, prange
import eye

TCMB = 2.7255
SUN = (8.2, 0.0, 0.02)


@njit(inline="always")
def _h(i, j, k, s):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 16)) * 2246822519) & 0xFFFFFFFF
    return h ^ (h >> 13)


@njit(inline="always")
def _g(h, x, y, z):
    h &= 15
    u = x if h < 8 else y
    v = y if h < 4 else (x if h == 12 or h == 14 else z)
    return (u if h & 1 == 0 else -u) + (v if h & 2 == 0 else -v)


@njit(fastmath=True)
def perlin(x, y, z, s):
    i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
    x, y, z = x - i, y - j, z - k
    u = x * x * x * (x * (x * 6 - 15) + 10)
    v = y * y * y * (y * (y * 6 - 15) + 10)
    w = z * z * z * (z * (z * 6 - 15) + 10)
    t = 0.0
    for c in range(8):
        a, b, e = c & 1, (c >> 1) & 1, c >> 2
        t += (u if a else 1 - u) * (v if b else 1 - v) * (w if e else 1 - w) * _g(_h(i + a, j + b, k + e, s), x - a, y - b, z - e)
    return t


@njit(fastmath=True)
def fbm(x, y, z, s, octaves, gain):
    """Unit-variance fractal noise with a turned lattice at each octave."""
    a, t, v = 1.0, 0.0, 0.0
    n = int(np.ceil(octaves))
    for o in range(n):
        t += a * min(1.0, octaves - o) * perlin(x, y, z, s + o)
        v += a * a * 0.075
        x, y, z = 1.6 * y + 1.2 * z + 7.1, -1.6 * x + 0.72 * y - 0.96 * z + 3.7, -1.2 * x - 0.96 * y + 1.28 * z + 1.3
        a *= gain
    return t / np.sqrt(v)


@njit(parallel=True, fastmath=True)
def _march(D, pix, seed, n):
    """Columns of dust, emission measure and cosmic-ray electrons, arbitrary units."""
    out = np.zeros((len(D), 3))
    L = np.array([[8.13, 0.075, 0.10, 0.118], [8.30, -0.10, -0.06, 0.112], [8.22, 0.05, -0.16, 0.150]])   # x, y, z, radius: big near shells
    for p in prange(len(D)):
        d = D[p]
        g = (24.0 / 0.004) ** (1.0 / n) - 1
        r = _h(p, 7, 3, seed) / 4294967296.0          # a random start hides the steps
        s = 0.004 * (1 + g * (r - 0.5))
        for q in range(n):
            ds = s * g
            x, y, z = 8.2 + d[0] * s, d[1] * s, 0.02 + d[2] * s
            R = np.sqrt(x * x + y * y)
            if abs(z) > 7 or R > 18:
                break
            ph = np.arctan2(y, x)
            az = abs(z)
            # detail finer than the pixel's footprint is left out
            oc = min(max(np.log2(0.35 / (pix * s + 1e-4)), 1.0), 9.0)
            wob = 0.35 * fbm(x * 0.5, y * 0.5, 0.0, seed + 40, 3, 0.55)
            arm = np.cos(4 * (ph - np.log(max(R, 0.3) / 3.0) / 0.23 + wob * 0.4))
            arm = np.exp(1.6 * (arm - 1))
            disc = np.exp(-(R - 8.2) / 3.2) * min(1.0, (R / 3.2) ** 2)
            hole = 1 - 0.85 * np.exp(-((x - 8.2) ** 2 + y * y + (z * 0.6) ** 2) / 0.07 ** 2)
            zz = 0.085 * (1 + 0.04 * max(R - 8, 0) ** 1.5)
            if az < 1.6:
                t = fbm(x * 2.9, y * 2.9, z * 4.0, seed, oc, 0.62)
                t2 = fbm(x * 0.9 + 3, y * 0.9, z * 1.4, seed + 60, min(oc + 1.5, 5.0), 0.6)
                rg = 1 - min(1.0, abs(fbm(x * 3.6 + 1, y * 3.6, z * 5.0, seed + 90, max(oc - 1, 1.0), 0.58)) * 1.1)
                v = np.exp(0.8 * t + 0.5 * t2 + 1.3 * rg * rg - 1.0)
                lay = np.exp(-(z / zz) ** 2 / 2) + 0.05 * np.exp(-az / 0.35)
                out[p, 0] += ds * disc * (0.25 + 1.5 * arm) * hole * lay * v
                e = fbm(x * 1.7 + 9, y * 1.7, z * 2.6, seed + 20, min(oc, 7.0), 0.55)
                hii = np.exp(1.5 * e - 1.1 + 0.7 * t)
                out[p, 1] += ds * disc * (0.05 + 2.2 * arm * arm) * hole * (np.exp(-(z / 0.055) ** 2 / 2) * hii + 0.02 * np.exp(-az / 0.5) * np.exp(0.5 * e))
            b = fbm(x * 0.35, y * 0.35, z * 0.5, seed + 30, min(oc, 5.0), 0.6)
            c = np.exp(-(R - 8.2) / 5.0) * (0.6 * np.exp(-az / 0.25) * (0.5 + arm) + 0.17 * np.exp(-az / 1.4))
            # old bubbles near the camera: their walls arch over the sky
            for i in range(3):
                r = np.sqrt((x - L[i, 0]) ** 2 + (y - L[i, 1]) ** 2 + (z - L[i, 2]) ** 2)
                k = fbm(x * 6, y * 6, z * 6, seed + 70 + i, min(oc, 4.0), 0.5)
                w = 0.010 + 0.004 * i
                fade = np.exp(-max(az - 0.12, 0.0) / 0.10)
                c += (3.6 - 0.9 * i) * fade * np.exp(-((r - L[i, 3] * (1 + 0.035 * k)) / w) ** 2) * np.exp(0.9 * k - 0.4)
            out[p, 2] += ds * c * np.exp(0.45 * b)
            s += ds
    return out


def columns(D, pix, seed=5, n=230):
    """Dust as optical depth at 353 GHz, free-free and synchrotron as K_RJ at 30 GHz."""
    c = _march(np.ascontiguousarray(D), pix, seed, n)
    hi = np.abs(D[:, 2]) > 0.5                  # |b| > 30 deg
    med = np.median(c[hi], 0)
    return dict(tau=c[:, 0] / med[0] * 2.2e-6, ff=c[:, 1] / med[1] * 6e-6, sync=c[:, 2] / med[2] * 34e-6)


def rj_to_cmb(ghz):
    x = 0.0479924 * ghz / TCMB
    return np.expm1(x) ** 2 / (x * x * np.exp(x))


def gaunt(ghz, te=8000.0):
    return np.log(4.955e-2 / ghz) + 1.5 * np.log(te)


def emission(col, ghz):
    """dT in K_CMB of each part at a frequency."""
    nu = ghz * 1e9
    k = rj_to_cmb(ghz)
    td, beta = 19.6, 1.55
    I = col["tau"] * (ghz / 353.0) ** beta * eye.planck_nu(nu, td)
    dust = I * eye.CC**2 / (2 * nu * nu * eye.KB) * k
    ff = col["ff"] * (30.0 / ghz) ** 2 * gaunt(ghz) / gaunt(30.0) * k
    sync = col["sync"] * (ghz / 30.0) ** -3.1 * k
    # spinning grains: a log-normal bump in flux near 25 GHz, tied to the dust
    s = lambda g: np.exp(-0.5 * (np.log(g / 25.0) / 0.5) ** 2) * (30.0 / g) ** 2
    ame = col["tau"] * 8.0 * s(ghz) / s(30.0) * k
    return dict(dust=dust, freefree=ff, synchrotron=sync, spinning=ame)


# survey satellite channels: GHz, beam arcmin, noise uK_CMB deg (Planck 2018 I; 545 and 857 from kJy/sr deg)
CHANNELS = [(30, 32.29, 2.5), (44, 27.94, 2.7), (70, 13.08, 3.5), (100, 9.66, 1.29), (143, 7.22, 0.55),
            (217, 4.90, 0.78), (353, 4.92, 2.56), (545, 4.67, 0.78e3 / 58.04), (857, 4.22, 0.72e3 / 2.27)]
