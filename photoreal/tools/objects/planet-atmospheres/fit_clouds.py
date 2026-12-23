"""Fits clouds.FIT to path-traced slabs: radiance in 64 directions and the total flux up and down. Prints constants and errors."""
import numpy as np
from scipy.optimize import minimize
import truth, clouds as C, worlds as W
from optics import MU, THETA, hg
TAUS, MU0 = (1.5, 4, 10, 30, 90), (.95, .65, .3)
f, P = C.blunt(C.droplet_phase()); mu, q = np.polynomial.legendre.leggauss(8); mu = (mu + 1) / 2; q = q / 2; ph = (np.arange(8) + .5) * np.pi / 8; M_, F_ = (x.ravel() for x in np.meshgrid(mu, ph, indexing='ij')); h = np.sqrt(1 - M_**2); w = 2 * M_ * np.repeat(q, 8) / 8; data = []
for tau in TAUS:
    k = tau * (1 - f) / 1000; L = W.Layers(np.linspace(1e9, 1e9 + 1000, 41), np.full((1, 40), k), np.full(40, k), P[None], np.array([.7]), 0., 1.)
    for m0 in MU0:
        s = np.array([np.sqrt(1 - m0 * m0), 0, m0])
        for up in (True, False):
            d = np.stack([h * np.cos(F_), h * np.sin(F_), -M_ if up else M_], -1); T, _ = truth.radiance(None, .55, np.array([0, 0, 1e9 + (1000.1 if up else .001)]), d, s, 500 if tau < 50 else 250, L=L); data.append((tau, m0, up, T * np.pi / m0, d @ s))
n = 60; x = np.arange(n + 1) / n; x = x * x * (3 - 2 * x); xm, dx = .5 * (x[1:] + x[:-1]), np.diff(x); PH = C.droplet_phase()
def model(p, tau, m0, up, cs):
    q0, q2 = 1 - p[0], 1 - p[1]; q1 = np.sqrt(q0 * q2); t = tau * xm; v = (t if up else tau - t)[:, None] / M_; a = tau * dx[:, None] / M_; s0 = p[4] * np.interp(np.arccos(np.clip(cs, -1, 1)), THETA, PH) / (4 * np.pi); s1 = p[5] * hg(cs, p[6]) / (4 * np.pi); s2 = p[2] * hg(cs, p[3]) / (4 * np.pi); J = np.array([C.diffuse(y * q2, tau * q2, m0) for y in t])[:, None]; t = t[:, None]
    return np.pi / m0 * np.sum(a * (s0 * np.exp(-q0 * (t / m0 + v)) + s1 * np.exp(-q1 * (t / m0 + v)) + q2 * np.exp(-q2 * v) * (s2 * np.exp(-q2 * t / m0) + p[7] * 3 / (4 * np.pi) * J)), 0)
def parts(p):
    r = []
    for tau, m0, up, T, cs in data: Y = model(p, tau, m0, up, cs); k = cs < .955; r.append((np.sum(w[k] * np.abs(Y - T)[k]) / np.sum(w[k] * T[k]), np.sum(w[k] * Y[k]) / np.sum(w[k] * T[k]) - 1))
    return np.array(r)
def cost(p):
    if min(p) < 0 or p[0] > .97 or p[1] > .95 or p[3] > .9 or p[6] > .97: return 9.
    r = parts(p); return r[:, 0].mean() + 2 * np.abs(r[:, 1]).mean()
if __name__ == '__main__':
    print('old', C.FIT, cost(np.append(C.FIT, 1.)[:8])); best = min((minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=800)) for x0 in (np.append(C.FIT[:7], 1.1), [.77, .87, 1.0, .3, .7, .1, .97, 1.15])), key=lambda b: b.fun); print('new', best.x.round(3), best.fun); r = parts(best.x)
    for d_, e in zip(data, r): print(f'tau {d_[0]:5} star cosine {d_[1]:.2f} {"up  " if d_[2] else "down"} direction error {100 * e[0]:4.0f} %  flux {100 * e[1]:+5.0f} %')
    print('mean direction error', r[:, 0].mean().round(3), 'mean flux error', np.abs(r[:, 1]).mean().round(3), 'worst flux', np.abs(r[:, 1]).max().round(3))
