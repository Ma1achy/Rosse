"""Hash, gradient noise and sums of it. Numba. Lattice noise can wrap in its first axis, for patterns that close round a disc."""
import math
import numpy as np
from numba import njit
F = dict(error_model='numpy', cache=True)


@njit(inline='always', **F)
def h3(i, j, k, s):
    h = (i * 0x8da6b343 ^ j * 0xd8163841 ^ k * 0xcb1ab31f ^ s * 0x9e3779b1) & 0xffffffff
    h = ((h ^ (h >> 15)) * 0x2c1b3c6d) & 0xffffffff; h = ((h ^ (h >> 12)) * 0x297a2d39) & 0xffffffff; return h ^ (h >> 15)


@njit(inline='always', **F)
def u01(i, j, k, s): return h3(i, j, k, s) * 2.3283064365386963e-10


@njit(inline='always', **F)
def _g(h, x, y, z): return ((h & 1023) / 511.5 - 1) * x + ((h >> 10 & 1023) / 511.5 - 1) * y + ((h >> 20 & 1023) / 511.5 - 1) * z


@njit(**F)
def noise(x, y, z, s, wrap=0):
    """Zero mean, unit variance to a few percent."""
    fx = math.floor(x); fy = math.floor(y); fz = math.floor(z); i = int(fx); j = int(fy); k = int(fz); x -= fx; y -= fy; z -= fz
    u = x * x * x * (x * (x * 6 - 15) + 10); v = y * y * y * (y * (y * 6 - 15) + 10); w = z * z * z * (z * (z * 6 - 15) + 10); i1 = i + 1
    if wrap: i %= wrap; i1 %= wrap
    a = _g(h3(i, j, k, s), x, y, z); a += u * (_g(h3(i1, j, k, s), x - 1, y, z) - a); b = _g(h3(i, j + 1, k, s), x, y - 1, z); b += u * (_g(h3(i1, j + 1, k, s), x - 1, y - 1, z) - b)
    c = _g(h3(i, j, k + 1, s), x, y, z - 1); c += u * (_g(h3(i1, j, k + 1, s), x - 1, y, z - 1) - c); d = _g(h3(i, j + 1, k + 1, s), x, y - 1, z - 1); d += u * (_g(h3(i1, j + 1, k + 1, s), x - 1, y - 1, z - 1) - d)
    a += v * (b - a); c += v * (d - c); return (a + w * (c - a)) * 3.4


@njit(**F)
def fbm(x, y, z, s, n, gain=.55, wrap=0):
    """Unit-variance sum of `n` octaves (may be fractional, so detail fades in with distance and never pops)."""
    a = 1.; t = 0.; q = 0.; o = 0
    while o < n:
        w = min(1., n - o); t += w * a * noise(x, y, z, s + 131 * o, wrap); q += a * a; x *= 2; y = y * 2 + 5.3; z = z * 2 + 9.1; wrap *= 2; a *= gain; o += 1
    return t / math.sqrt(q) if q > 0 else 0.


@njit(**F)
def ridge(x, y, z, s, n, gain=.6, wrap=0):
    """Threads: near 1 on the zero lines of the noise. 0 to 1."""
    a = 1.; t = 0.; q = 0.; m = 1.
    for o in range(n):
        r = max(0., 1 - .8 * abs(noise(x, y, z, s + 131 * o, wrap))); r *= r * m; t += a * r; q += a; m = min(1., 1.5 * r + .2); x *= 2; y = y * 2 + 5.3; z = z * 2 + 9.1; wrap *= 2; a *= gain
    return t / q
