"""Hash and value noise shared by scene.py, structure.py and pieces.py."""
import numpy as np
from numba import njit
@njit(cache=True, fastmath=True)
def _h(i, j, s): n = (i * 374761393 + j * 668265263 + s * 1442695041) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return (n ^ (n >> 16)) / 4294967295.
@njit(cache=True, fastmath=True)
def vn2(x, y, s, wrap=0):
    """Smooth value noise, -1 to 1. wrap: period along x."""
    i, j = int(np.floor(x)), int(np.floor(y)); f, g = x - i, y - j; f = f * f * f * (f * (6 * f - 15) + 10); g = g * g * g * (g * (6 * g - 15) + 10); a, b = (i % wrap, (i + 1) % wrap) if wrap else (i, i + 1)
    return ((_h(a, j, s) * (1 - f) + _h(b, j, s) * f) * (1 - g) + (_h(a, j + 1, s) * (1 - f) + _h(b, j + 1, s) * f) * g) * 2 - 1
@njit(cache=True, fastmath=True)
def vn3(x, y, z, s, oc):
    o = 0.; a = 1.
    for k in range(oc):
        i, j, l = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); f, g, h = x - i, y - j, z - l; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); h = h * h * (3 - 2 * h); v = 0.
        for q in range(8): e, m, n = q & 1, q >> 1 & 1, q >> 2; v += (f if e else 1 - f) * (g if m else 1 - g) * (h if n else 1 - h) * _h(i + e, (j + m) * 57 + (l + n) * 7919, s + k)
        o += a * (2 * v - 1); a *= .55; x *= 2.07; y *= 2.07; z *= 2.07
    return o
