"""Constants (SI unless named), the seeded hash and the inverse distributions every module shares."""
import math

G = 6.6743e-11
C = 2.99792458e8
H = 6.62607015e-34
KB = 1.380649e-23
SB = 5.670374419e-8
MSUN, RSUN, LSUN, TSUN = 1.98847e30, 6.957e8, 3.828e26, 5772.0
MEARTH, REARTH = 5.9722e24, 6.3710e6
MJUP, RJUP = 317.83, 11.209          # in Earth units (radius: equatorial, 71,492 km over 6,378 km)
RJUP_VOL = 10.973                    # volume-equivalent radius of Jupiter, Earth units
AU = 1.495978707e11
YEAR, DAY = 3.15576e7, 86400.0
GSUN = 27400.0                       # cm/s2, the unit evolve.py wants
MSUN_E = MSUN / MEARTH               # Earth masses in a Sun
MU = 2.34 * 1.66053907e-27           # mean molecular mass of disc gas

M32 = 0xFFFFFFFF


def pcg4(x, y, z, w):
    """pcg4d (Jarzynski & Olano 2020): four 32-bit words in, four out. u32 arithmetic only, so the same in WGSL."""
    x = (x * 1664525 + 1013904223) & M32; y = (y * 1664525 + 1013904223) & M32
    z = (z * 1664525 + 1013904223) & M32; w = (w * 1664525 + 1013904223) & M32
    x = (x + y * w) & M32; y = (y + z * x) & M32; z = (z + x * y) & M32; w = (w + y * z) & M32
    x ^= x >> 16; y ^= y >> 16; z ^= z >> 16; w ^= w >> 16
    x = (x + y * w) & M32; y = (y + z * x) & M32; z = (z + x * y) & M32; w = (w + y * z) & M32
    return x, y, z, w


# Streams. A number is never renumbered or reused: adding a draw must not change any existing system.
class S:
    ARCH, GIANT, INNER, OUTER, PLANET, ORBIT, SPIN, MOON, RING, BELT, DISC, EVENT, AIR, EMBRYO, GAP, PATTERN = range(1, 17)


class Rand:
    """Addressed random numbers: value = f(64-bit system key, stream, index, draw). No state, any order."""

    def __init__(self, key):
        key = int(key) & 0xFFFFFFFFFFFFFFFF
        self.key, self.lo, self.hi = key, key & M32, key >> 32

    def u(self, stream, index=0, draw=0):
        """Uniform in (0, 1): the 32-bit word plus a half, so 0 and 1 never occur."""
        w = pcg4(self.lo, self.hi, (stream << 20) | index, draw >> 2)[draw & 3]
        return (w + 0.5) / 4294967296.0

    def n(self, stream, index=0, draw=0):
        return normal(self.u(stream, index, draw))

    def child(self, stream, index):
        a = pcg4(self.lo, self.hi, (stream << 20) | index, 0xC0DE)
        return Rand(a[0] | (a[1] << 32))


def normal(p):
    """Inverse of the normal distribution, Acklam's rational fit; relative error below 1.2e-9."""
    a = (-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.3577518672690, -30.66479806614716, 2.506628277459239)
    b = (-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572)
    c = (-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783)
    d = (0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416)
    if p < 0.02425 or p > 0.97575:
        q = math.sqrt(-2 * math.log(min(p, 1 - p)))
        v = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
        return v if p < 0.5 else -v
    q = p - 0.5; r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


def poisson(u, mean, top=64):
    """Inverse Poisson."""
    p = math.exp(-mean); c = p; k = 0
    while u > c and k < top:
        k += 1; p *= mean / k; c += p
    return k


def rayleigh(u, sigma):
    return sigma * math.sqrt(-2 * math.log(1 - u))


def power(u, lo, hi, slope):
    """dN/dln x proportional to x^slope between lo and hi."""
    if abs(slope) < 1e-9:
        return lo * (hi / lo)**u
    a, b = lo**slope, hi**slope
    return (a + u * (b - a))**(1 / slope)


def broken_power(u, lo, mid, hi, s1, s2):
    """dN/dln x = (x/mid)^s1 below mid and (x/mid)^s2 above."""
    w1 = (1 - (lo / mid)**s1) / s1
    w2 = ((hi / mid)**s2 - 1) / s2
    v = u * (w1 + w2)
    if v < w1:
        return mid * ((lo / mid)**s1 + v * s1)**(1 / s1)
    return mid * (1 + (v - w1) * s2)**(1 / s2)


def smoothstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def clamp(x, a, b):
    return min(max(x, a), b)
