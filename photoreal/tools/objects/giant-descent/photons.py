"""The light solver against photons. The same voxels, gas and haze, traced one photon at a time with full phase functions (nothing folded away), sides wrapped round.
EXACT for the field given, up to noise. Reports the share sent back to space and the mean light at each height. python3 photons.py [photons]"""
import sys
import numpy as np
from numba import njit, prange
import scene as SC
@njit(cache=True)
def _hg(g):
    if abs(g) < 1e-3: return 2 * np.random.random() - 1
    s = (1 - g * g) / (1 - g + 2 * g * np.random.random()); return (1 + g * g - s * s) / (2 * g)
@njit(cache=True)
def _ray():
    while True:
        m = 2 * np.random.random() - 1
        if np.random.random() < .5 * (1 + m * m): return m
@njit(parallel=True, cache=True)
def _run(D, S, gas_s, gas_a, haze_s, sp_t, sp_w, sp_g, hg, zs, cell, sun, n, seed):
    """D: density [x, y, z, 4]; per layer gas scattering, all smooth absorption, haze scattering; per kind extinction at full density, albedo, asymmetry."""
    nx, ny, nz, _ = D.shape; nt = 64; up = np.zeros(nt); ab = np.zeros(nt); tr = np.zeros((nt, nz)); dz = zs[1] - zs[0]; L = nx * cell
    maj = np.zeros(nz)
    for k in range(nz):
        m = 0.
        for i in range(nx):
            for j in range(ny):
                e = 0.
                for q in range(4): e += D[i, j, k, q] * sp_t[q]
                m = max(m, e)
        maj[k] = m + gas_s[k] + gas_a[k] + haze_s[k]
    for t in prange(nt):
        np.random.seed(seed + t)
        for _ in range(n // nt):
            x, y = np.random.random() * L, np.random.random() * L; k = nz - 1; f = dz * .999999; a, b, c = -sun[0], -sun[1], -sun[2]; w = 1.
            while True:
                d = -np.log(1 - np.random.random()) / maj[k]; e = (dz - f) / c if c > 0 else f / -c if c < 0 else 1e30; h = min(d, e); tr[t, k] += w * h; x = (x + a * h) % L; y = (y + b * h) % L; f += c * h
                if e <= d:
                    if c > 0: k += 1; f = 0.
                    else: k -= 1; f = dz
                    if k >= nz: up[t] += w; break
                    if k < 0: ab[t] += w; break
                    continue
                i, j = min(int(x / cell), nx - 1), min(int(y / cell), ny - 1); u = np.random.random() * maj[k]
                if u < gas_s[k]: m = _ray()
                elif u < gas_s[k] + haze_s[k]: m = _hg(hg)
                elif u < gas_s[k] + haze_s[k] + gas_a[k]: ab[t] += w; break
                else:
                    u -= gas_s[k] + haze_s[k] + gas_a[k]; q = 0
                    while q < 4 and u >= D[i, j, k, q] * sp_t[q]: u -= D[i, j, k, q] * sp_t[q]; q += 1
                    if q == 4: continue
                    if np.random.random() > sp_w[q]: ab[t] += w; break
                    m = _hg(sp_g[q])
                s = np.sqrt(max(1 - m * m, 0)); p = 2 * np.pi * np.random.random(); o = np.sqrt(max(1 - c * c, 1e-12)); ca, sa = np.cos(p), np.sin(p)
                if o > 1e-5: a, b, c = a * m + s * (a * c * ca - b * sa) / o, b * m + s * (b * c * ca + a * sa) / o, c * m - s * o * ca
                else: a, b, c = s * ca, s * sa, m * np.sign(c)
    return up.sum() / n, ab.sum() / n, tr.sum(0) / n / dz
def compare(n=60000, ln=64, lz=44, amounts=(.8, .7, .6), bands=(1, 4, 7), sun=(50, 120), storm=0.):
    def pages(N, cell): p = np.zeros((N, N, 8), 'f4'); p[..., 0], p[..., 1], p[..., 2], p[..., 3], p[..., 4], p[..., 5], p[..., 7] = *amounts, storm, .5, .3, 1.; return p
    s = SC.Scene('jupiter', sun=sun, blocks=((128, 1.5, 88, ln, lz),), pages=pages, rounds=30, verbose=False, zdeep=-250.); u = s.u; cell = 1.5 * u; a = (np.arange(128) + .5 - 64) * cell; zs = np.linspace(-249., 150., 267); zc = .5 * (zs[1:] + zs[:-1]); D = np.zeros((128, 128, 266, 4), np.float32)
    for i, x in enumerate(a):
        for j, y in enumerate(a): D[i, j] = s.probe(0, x, y, zc)[:, 16:]
    m = s.m; tab = m.table(zc[0], zc[1] - zc[0], 266); f = m.haze_g**2; k = m.decks; mx = [max(d.sig * 4.2, 11. / u if i == s.storm else 0.) for i, d in enumerate(k)] + [.16 / u]; out = []; b0 = s.budget()
    for b in bands:
        up, ab, tr = _run(D, D, tab[:, b].astype(float), (tab[:, 8 + b] + tab[:, 32 + b] + .5 * tab[:, 40 + b]).astype(float), (tab[:, 24 + b] / (1 - f)).astype(float), np.array(mx), np.array([d.om[b] for d in k] + [.9999]), np.array([d.g for d in k] + [.9]), m.haze_g, zs, cell, s.sun, n, 5)
        P = np.mean([s.probe(0, x, y, zc)[:, :16] for x in a[::9] for y in a[::9]], 0); ours = (P[:, b] / s.Ecol[b] + P[:, 8 + b]); truth = tr * s.sun[2]; out.append((SC.LAM[b], up, float(b0[1, b] / b0[0, b]), zc, truth, ours))
    return out
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60000
    for lab, am, st in (('thick decks', (.8, .7, .6), 0.), ('thin decks', (.35, .4, .4), 0.), ('storms', (.8, .7, .6), .8)):
        for lam, up, ours, z, t, o in compare(n, am, storm=st): print(f'{lab}, {lam:.2f} um: sent back {up:.3f}, ours {ours:.3f}; light at heights (photons / ours)', ' '.join(f'{h:.0f} km {np.interp(h, z, t):.3f}/{np.interp(h, z, o):.3f}' for h in (60, 15, -5, -35, -80, -120)), flush=True)
