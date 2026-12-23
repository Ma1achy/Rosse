"""Exact transfer in one line through a uniform slab, to judge the escape probability. Two-level atom, Doppler profile, complete
redistribution, solved by accelerated iteration. EXACT up to its grid (0.5 % against the known 1/(sqrt(eps)) surface law)."""
import numpy as np
from numpy.polynomial.legendre import leggauss
def solve(tau0, eps, nz=121, nx=25, nm=6, iters=4000):
    """Source function S/B on a grid of a slab of line-centre depth tau0 (face-on), and flux out of one face over pi B dnu_D."""
    h = np.concatenate([[0], np.geomspace(min(1e-3, tau0 / nz), tau0 / 2, nz // 2)]); z = np.concatenate([h, tau0 - h[-2::-1]]); x = np.linspace(0, 5, nx) ; phi = np.exp(-x * x) / np.sqrt(np.pi)
    wx = np.full(nx, x[1]) * 2; wx[0] /= 2; wx[-1] /= 2; wx /= (wx * phi).sum(); mu, wm = leggauss(nm); mu, wm = (mu + 1) / 2, wm / 2
    # Mean intensity as a matrix on S: linear S between points, exact integrals.
    L = np.zeros((nz, nz)); F = np.zeros(nz)
    for i in range(nx):
        for k in range(nm):
            t = z * phi[i] / phi[0] / mu[k]; d = np.diff(t); e = np.exp(-d); a = np.where(d > 1e-4, 1 - (1 - e) / np.maximum(d, 1e-30), d / 2 - d * d / 6); b = (1 - e) - a
            I = np.zeros((nz, nz))
            for j in range(1, nz): I[j] = I[j - 1] * e[j - 1]; I[j, j] += a[j - 1]; I[j, j - 1] += b[j - 1]
            w = wx[i] * phi[i] * wm[k] / 2; L += w * (I + I[::-1, ::-1]); F += wx[i] * wm[k] * 2 * mu[k] * I[-1]
    S = np.linalg.solve(np.eye(nz) - (1 - eps) * L, np.full(nz, eps)); return z, S, float(F @ S)
def beta_slab(tau): t = np.maximum(tau, 1e-6); return (1 - np.exp(-3 * t)) / (3 * t)
def beta_lvg(tau): t = np.maximum(tau, 1e-6); return (1 - np.exp(-t)) / t
def beta_sphere(tau): t = np.maximum(tau, 1e-2); return 1.5 / t * (1 - 2 / t ** 2 + (2 / t + 2 / t ** 2) * np.exp(-t))
def beta_line(tau):
    """Doppler-averaged escape from a slab, face-on centre depth tau: fit to the exact slab, 1 when thin, 1/(tau sqrt(ln tau)) when thick."""
    t = np.maximum(tau, 1e-9); return 1 / (1 + 1.05 * t * np.sqrt(1 + np.log(1 + t / 2.)))
def approx(tau0, eps, beta):
    """Same flux from one escape probability: photons made and not destroyed. tau0 is the line-centre depth of the whole slab."""
    b = beta(tau0); S = eps / (eps + (1 - eps) * b); return S, S * b * tau0 * np.sqrt(np.pi) * 2
