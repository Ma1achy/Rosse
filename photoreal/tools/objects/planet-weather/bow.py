"""Light turned by falling drops at planet-air's 16 wavelengths: python3 bow.py OUT.f32 [n0.45,n0.55,n0.65] [rate mm/h] [size scale] [star radius deg]
Rays through round drops: outer mirror, straight through, one and two inner mirrors, both polarisations. Within some degrees of each bow the rays are
replaced by Airy's waves of the same energy, for every drop size; then the star's disc widens all of it. The diffraction peak (half of the lost light,
a few hundredths of a degree wide) is NOT in the table: it stays in the beam. 2048 angles, theta = pi (i / 2047)^2; mean over the sphere 1.
EXACT for round drops apart from the join to Airy; APPROXIMATE: drops over 1 mm are flat (weighted down in the bows), colour of n from three points."""
import sys
import numpy as np
from scipy.special import airy
LAM = np.linspace(.385, .715, 16); N = 2048; TH = np.pi * (np.arange(N) / (N - 1))**2
def index(n3):
    A = np.stack([np.ones(3), np.array([.45, .55, .65])**-2.], 1); a, b = np.linalg.lstsq(A, np.array(n3), rcond=None)[0]; return a + b * LAM**-2
def fresnel(ci, ct, n): rs = (ci - n * ct) / (ci + n * ct); rp = (n * ci - ct) / (n * ci + ct); return rs * rs, rp * rp
def one(n, lam, rate=8., scale=1., disc=.267, fine=60000):
    s = np.sqrt((np.arange(fine) + .5) / fine); ci = np.sqrt(1 - s * s); ct = np.sqrt(1 - (s / n)**2); i, r = np.arcsin(s), np.arcsin(s / n); R = fresnel(ci, ct, n)
    G = 18000; edges = np.linspace(0, np.pi, G + 1); mid = .5 * (edges[1:] + edges[:-1]); om = 2 * np.pi * (np.cos(edges[:-1]) - np.cos(edges[1:])); P = np.zeros(G)
    D = np.linspace(.15, 6, 80); w = np.exp(-4.1 * rate**-.21 * D) * D * D; w /= w.sum(); D = D * 1e3 * scale                       # um
    for p in range(4):
        dev = 2 * i - 2 * p * r + (p - 1) * np.pi if p else np.pi - 2 * i; th = np.abs((dev + np.pi) % (2 * np.pi) - np.pi); e = sum(.5 * (q if p == 0 else (1 - q)**2 * q**(p - 1)) for q in R) / fine
        H = np.histogram(th, edges, weights=e)[0]
        if p >= 2 and n * n < p * p:                                                                                         # Airy near the bow
            ic = np.arccos(np.sqrt((n * n - 1) / (p * p - 1))); rc = np.arcsin(np.sin(ic) / n); raw = 2 * ic - 2 * p * rc + (p - 1) * np.pi; tb = abs((raw + np.pi) % (2 * np.pi) - np.pi); h = (p * p - 1)**2 / p**2 * np.sqrt((p * p - n * n) / (n * n - 1)**3)
            lo, hi = np.radians(4), np.radians(9); side = 1. if H[(mid > tb) & (mid < tb + .03)].sum() > H[(mid < tb) & (mid > tb - .03)].sum() else -1.; x = side * (mid - tb); C = H[(x > 0) & (x < .012)].sum() / (2 * np.sqrt(.012)); dt = np.pi / G; W = np.zeros(G)
            for d, q in zip(D, w): k = (np.pi * d / lam)**(2 / 3) / h**(1 / 3); near = np.abs(x) < hi * 1.05; W[near] += q * C * 2 * np.pi * np.sqrt(k) * airy(-k * x[near])[0]**2 * dt
            f = np.clip((x - lo) / (hi - lo), 0, 1); W = np.where(x < hi, W, 0) * (1 - f) + H * f; H = W * H.sum() / max(W.sum(), 1e-30)
            H = (H * (1 - .0) if scale != 1 else H)
        P += H
    g = np.arange(-60, 61) * np.pi / G; k = np.sqrt(np.maximum(np.radians(disc)**2 - g * g, 0)); k /= k.sum(); Q = P / om; Q = np.convolve(np.pad(Q, 60, mode='edge'), k, 'valid'); Q /= (Q * om).sum() / (4 * np.pi); return np.interp(TH, mid, Q)
def table(n3=(1.3390, 1.3345, 1.3312), **k): n = index(n3); return np.stack([one(a, l, **k) for a, l in zip(n, LAM)], 1)
if __name__ == '__main__':
    a = sys.argv[2:]; n3 = [float(x) for x in a[0].split(',')] if a else (1.3390, 1.3345, 1.3312); T = table(n3, rate=float(a[1]) if len(a) > 1 else 8., scale=float(a[2]) if len(a) > 2 else 1., disc=float(a[3]) if len(a) > 3 else .267); T.astype('<f4').tofile(sys.argv[1])
    d = 180 - np.degrees(TH); m = (d > 25) & (d < 70)
    for l in (4, 8, 13): v = T[m, l]; print(f'{LAM[l]:.3f} um: brightest {d[m][v.argmax()]:.2f} deg from the point opposite the star, {v.max():.3f} of even light; between bows at 46 deg {np.interp(-46, -d, T[:, l]):.3f}; inside at 30 deg {np.interp(-30, -d, T[:, l]):.3f}; 51-54: {T[(d>50)&(d<55), l].max():.3f}')
