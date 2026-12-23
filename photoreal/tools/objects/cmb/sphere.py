"""Scalar spherical harmonics on Gauss-Legendre rings. Our own, for checks and
for the part of the sky that is drawn at random. EXACT to rounding."""
from __future__ import annotations
import numpy as np
import scipy.fft as sf
from numba import njit, prange


class Grid:
    def __init__(self, nlat, nlon=None):
        self.mu, self.w = np.polynomial.legendre.leggauss(nlat)
        self.nlat, self.nlon = nlat, nlon or 2 * nlat
        self.phi = 2 * np.pi * np.arange(self.nlon) / self.nlon

    def directions(self):
        s = np.sqrt(1 - self.mu**2)[:, None]
        return np.stack([s * np.cos(self.phi), s * np.sin(self.phi), np.broadcast_to(self.mu[:, None], (self.nlat, self.nlon))], -1)


@njit(parallel=True, fastmath=True, cache=True)
def _leg(F, mu, w, lmax, synth, alm):
    """F: ring Fourier modes (nlat, lmax+1). Scaled recurrence, so no underflow."""
    nlat = len(mu)
    out_f = np.zeros((nlat, lmax + 1), np.complex128)
    for mm in prange(lmax + 1):
        m = mm // 2 if mm % 2 == 0 else lmax - mm // 2     # pair long and short columns
        l = np.arange(lmax + 1).astype(np.float64)
        A, B = np.zeros(lmax + 2), np.zeros(lmax + 2)
        for q in range(m + 1, lmax + 1):
            A[q] = np.sqrt((4 * l[q] ** 2 - 1) / (l[q] ** 2 - m * m))
            B[q] = np.sqrt(((l[q] - 1) ** 2 - m * m) / (4 * (l[q] - 1) ** 2 - 1)) if q > m + 1 else 0.0
        lg = -0.5 * np.log(4 * np.pi)
        for q in range(1, m + 1):
            lg += 0.5 * np.log((2 * q + 1) / (2.0 * q))
        for i in range(nlat):
            s = 0.5 * np.log(1 - mu[i] * mu[i])
            e = lg + m * s
            p0, p1, sc = 0.0, 1.0, e
            f, t = F[i, m] * w[i], 0j
            for q in range(m, lmax + 1):
                if q > m:
                    p2 = A[q] * (mu[i] * p1 - B[q] * p0)
                    p0, p1 = p1, p2
                    if abs(p1) > 1e100:
                        p0 *= 1e-100
                        p1 *= 1e-100
                        sc += 230.25850929940458
                if sc > -400:             # p1 may be as large as 1e100
                    v = p1 * np.exp(sc)
                    if synth:
                        t += alm[q, m] * v
                    else:
                        alm[q, m] += f * v
            out_f[i, m] = t
    return out_f


def analyse(map_, grid, lmax):
    F = sf.rfft(map_, axis=1, workers=4)[:, : lmax + 1] * (2 * np.pi / grid.nlon)
    alm = np.zeros((lmax + 1, lmax + 1), np.complex128)
    _leg(np.ascontiguousarray(F), grid.mu, grid.w, lmax, False, alm)
    return alm


def synthesise(alm, grid):
    lmax = len(alm) - 1
    F = _leg(np.zeros((grid.nlat, lmax + 1), np.complex128), grid.mu, grid.w, lmax, True, alm)
    return sf.irfft(F, grid.nlon, axis=1, workers=4) * grid.nlon


def power(alm, blm=None):
    b = alm if blm is None else blm
    p = (alm * b.conj()).real
    return (p[:, 0] + 2 * p[:, 1:].sum(1)) / (2 * np.arange(len(alm)) + 1)


def gaussian(cl, seed):
    rng = np.random.default_rng(seed)
    n = len(cl)
    a = (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))) / np.sqrt(2)
    a[:, 0] = a[:, 0].real * np.sqrt(2)
    return np.tril(a) * np.sqrt(cl)[:, None]
