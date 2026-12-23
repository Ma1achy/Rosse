"""The code under test, seen only through its public entry points. Nothing here is used by truth.py.

lensing-system  path.final : (status, last leg position, last leg direction)
Its space is isotropic: a hole of mass 1 at areal (Boyer-Lindquist) r sits at rho, r = rho + 1 + (1 - a^2)/(4 rho).
"""
import math, os, sys
import numpy as np
from numba import njit, prange

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lensing-system'))
import path as P                                                                     # noqa: E402

# what the engine is told to use, and the same code pushed to its limit
FAST, TIGHT = P.FAST, P.TRUE


def rho_of(r, a=0.0): b = r - 1; return 0.5 * (b + math.sqrt(max(b * b - (1 - a * a), 0)))
def r_of(rho, a=0.0): return rho + 1 + (1 - a * a) / (4 * rho)


@njit(parallel=True, cache=True)
def _final(x, D, L, Te, opt):
    n = D.shape[0]; st = np.empty(n, np.int64); X = np.empty((n, 3)); E = np.empty((n, 3)); s = np.empty(n)
    for i in prange(n):
        a, b, c, k, e = P.final(x, D[i], L, Te, opt)
        st[i] = a; X[i] = b; E[i] = c; s[i] = k
    return st, X, E, s


def final(x, d, lenses, opt=None):
    """d (..., 3) unit directions from x. Returns status, leg start, leg direction, integrator steps."""
    d = np.asarray(d, float); q = d.shape[:-1]; L, Te = lenses.arrays()
    st, X, E, s = _final(np.asarray(x, float), np.ascontiguousarray(d.reshape(-1, 3)), L, Te, FAST if opt is None else opt)
    return st.reshape(q), X.reshape(d.shape), E.reshape(d.shape), s.reshape(q)


def one_hole(a=0.0, rs=600.0): return P.Lenses().add(P.hole((0, 0, 0), 1.0, (0, 0, a), rs))


def hole_sky(r0, th0, d, a=0.0, opt=None, rs=600.0):
    """Same question as truth.sky: camera at Boyer-Lindquist (r0, th0), phi = 0."""
    x = rho_of(r0, a) * np.array([math.sin(th0), 0, math.cos(th0)])
    st, X, E, s = final(x, d, one_hole(a, rs), opt); return st, E, s
