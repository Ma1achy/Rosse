"""Where does green near the horizon come from? Signed distance from the white-light line (Duv, CIE 1960; + is green),
for the same sky with one cause changed at a time, then after each step of the camera."""
import numpy as np, air, develop as D
from check import probe, BIN, HERE
from air import O, LAM
import os
def uv(X): X = np.asarray(X); s = X[..., 0] + 15 * X[..., 1] + 3 * X[..., 2]; return np.stack([4 * X[..., 0] / s, 6 * X[..., 1] / s], -1)
T = np.geomspace(1700, 60000, 900); fine = np.linspace(.38, .74, 121); LOCUS = uv(np.array([O.planck(fine, t) for t in T]) @ (O.cie(fine)))
def duv(X):
    p = uv(X); d = p[..., None, :] - LOCUS; i = np.argmin((d**2).sum(-1), -1); q = LOCUS[np.clip(i, 1, len(T) - 2)]; t = LOCUS[np.clip(i, 1, len(T) - 2) + 1] - LOCUS[np.clip(i, 1, len(T) - 2) - 1]; v = p - q; return np.hypot(*np.moveaxis(v, -1, 0)) * np.sign(v[..., 1] * -t[..., 0] + v[..., 0] * t[..., 1]) * 1000, T[i]
V = [(1, 90), (3, 90), (8, 90), (20, 90), (45, 90), (3, 180), (12, 180), (3, 30), (20, 0), (45, 0)]
def rows(name, L, lam=LAM): X = O.to_xyz(L, lam); d, t = duv(X); print(f'{name:36s}', ' '.join(f'{a:+5.1f}/{b / 1000:4.1f}' for a, b in zip(d, t)))
def ensure(n):
    if not os.path.exists(f'{HERE}/out/{n}.air'): air.export(air.RECORDS[n](), f'{HERE}/out/{n}.air')
if __name__ == '__main__':
    for sun in (5., 1.):
        print(f'\nstar {sun} deg.  views (el, az): {V}\nDuv x 1000 / thousand K'); q = [(2, *v, sun) for v in V]; P = {}
        for n in ('earth', 'ozone_free', 'molecules', 'earth_hazy'): ensure(n); P[n] = probe(n, q)[0]; rows(n, P[n])
        rows('earth, scattered once only', probe('earth', q, ['multi=0'])[0])
        for k, idx in (('6 wavelengths', [0, 3, 6, 9, 12, 15]), ('4 wavelengths', [1, 5, 9, 13])): rows('earth, ' + k, P['earth'][:, idx], LAM[idx])
        L = P['earth']; w = O.star_irradiance(LAM)
        # three bands: cross-sections taken at 680, 550, 440 nm, the usual shader values, white = the star's colour
        i3 = np.array([[np.interp(x, LAM, l / w) for x in (.68, .55, .44)] for l in L]) * O.to_rgb(w, LAM); X3 = i3 @ D.M.T; d, t = duv(X3); print(f'{"earth, R G B at 680 550 440 nm":36s}', ' '.join(f'{a:+5.1f}/{b / 1000:4.1f}' for a, b in zip(d, t)))
        R = O.to_rgb(L, LAM)
        for wb in (6500, 5500, 5000): X = R @ D.balance(wb).T @ D.M.T; d, t = duv(X); print(f'{"after white balance " + str(wb):36s}', ' '.join(f'{a:+5.1f}/{b / 1000:4.1f}' for a, b in zip(d, t)))
        x = R @ D.balance(5500).T; x = x / (x @ D.Y)[:, None] * .25; f = D.film(D.gamut(x)); d, t = duv(f @ D.M.T); print(f'{"after the film curve":36s}', ' '.join(f'{a:+5.1f}/{b / 1000:4.1f}' for a, b in zip(d, t)))
