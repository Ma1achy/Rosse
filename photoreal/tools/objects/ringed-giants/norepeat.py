"""Does the field of pieces repeat? python3 norepeat.py OUTDIR [ring ...]   Map from above -> power spectrum and autocorrelation; the first pass's block is the control.
Flatness: power over its smooth surroundings. For a field with no period the strongest of n cells is about ln n; a period stands far above that."""
import sys, os, numpy as np, swarm as W
from numpy.fft import fft2, fftshift, ifft2
AT = dict(A=(.5, 128e6), B=(2.4, 107e6), C=(.09, 83.2e6), CD=(.12, 119.5e6), uranus=(1.35, 51149e3), rock=(.9, 12e6), young=(.7, 1.217e8))
# classes under some 12 cm are left out: they number millions and follow the same rule
def field(kind, half=256., t=0., steps=112, seed=7, at=(0., 0.)):
    k = dict(W.KIND[kind]); tau, r = AT[kind]; k['ncl'] = min(k['ncl'], 5); s = kind if kind in W.GM else 'saturn'; om, ka, nu = W.rates(s, r, {'uranus': 25559e3, 'rock': 6900e3}.get(s, 60268e3)); K = W.pack(k, tau, om, ka, nu, 1, seed, W.eta(kind)); b = W.pieces(K, W.want((at[0], at[1], 500.), near=half * 1.42, half=.0001, pix=1e-9, far=half * 1.42 * 1.85), t, steps); b = b[(abs(b['p'][:, 0]) < half + 9) & (abs(b['p'][:, 1]) < half + 9)]      # the outer 45 % is a hand-over: cut it off
    return K, b
def raster(x, y, r, half, n):
    """Share of each cell under pieces (soft discs; overlaps capped): the view from above, no light."""
    o = np.zeros((n, n)); h = 2 * half / n; m = (abs(x) < half + 8) & (abs(y) < half + 8); x, y, r = x[m], y[m], r[m]; R = np.ceil(r / h + 1).astype(int); i, j = np.floor((x + half) / h).astype(int), np.floor((y + half) / h).astype(int); u, v = (x + half) / h - i - .5, (y + half) / h - j - .5
    for s in np.unique(R):
        q = R == s
        for a in range(-s, s + 1):
            for b in range(-s, s + 1):
                w = np.clip(r[q] / h - np.hypot(a - u[q], b - v[q]) + .5, 0, 1); A, B = i[q] + a, j[q] + b; g = (A >= 0) & (B >= 0) & (A < n) & (B < n) & (w > 0); np.add.at(o, (A[g], B[g]), w[g])
    return np.minimum(o, 1.)
def spectrum(M):
    n = len(M); w = np.hanning(n); M = M - M.mean(); return fftshift(abs(fft2(M * np.outer(w, w)))**2)
def flat(P, s=9):
    """Power over the mean of its neighbourhood (the cell itself left out)."""
    k = 2 * s + 1; n = len(P); c = np.pad(P, s, mode='wrap'); q = np.cumsum(np.cumsum(np.pad(c, ((1, 0), (1, 0))), 0), 1); m = q[k:, k:] - q[:-k, k:] - q[k:, :-k] + q[:-k, :-k]; e = np.add.reduce([np.roll(P, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)]); return P / ((m - e) / (k * k - 9))
def peaks(M, half, lags=20.):
    P = spectrum(M); F = flat(P); n = len(M); f = np.fft.fftshift(np.fft.fftfreq(n, 2 * half / n)); a, b = np.meshgrid(f, f, indexing='ij'); q = np.hypot(a, b); ok = (q > 4 / (2 * half)) & (q < 1.); i = np.argmax(np.where(ok, F, 0)); D = M - M.mean(); w = np.hanning(n); W2 = np.outer(w, w); num = ifft2(abs(fft2(D * W2, (2 * n, 2 * n)))**2).real; den = ifft2(abs(fft2(W2, (2 * n, 2 * n)))**2).real; A = fftshift(num / np.maximum(den, den.max() * .02)); A = A / A[n, n]; l = (np.arange(2 * n) - n) * 2 * half / n; x, y = np.meshgrid(l, l, indexing='ij'); d = np.hypot(x, y); far = (d > 60) & (d < half * 1.1) & (fftshift(den) > .05 * den.max()); j = np.argmax(np.where(far, A, -1)); return dict(spec=float(F.flat[i]), expect=float(np.log(ok.sum() / 2.6)), at=(1 / max(q.flat[i], 1e-9)), auto=float(A.flat[j]), autoat=float(d.flat[j]), autostd=float(A[far].std())), F, A
def lanes(K, kind, F, half):
    """Flatness of the spectrum exactly at the cell sizes used: lanes across, seats along, first three harmonics."""
    k = dict(W.KIND[kind]); k['ncl'] = min(k['ncl'], 5); n = len(F); q = k['q']; o = []; tau = K[0]; eta = K[15]
    for c in range(k['ncl']):
        b = k['rmax'] / 2**c; a = b / 2; m = lambda p, a, b: np.log(b / a) if abs(p + 1) < 1e-9 else (b**(p + 1) - a**(p + 1)) / (p + 1); tc = tau * m(2 - q, a, b) / m(2 - q, k['rmax'] / 2**k['ncl'], k['rmax']); nn = tc / (np.pi * m(2 - q, a, b) / m(-q, a, b) * eta) * (1 if c == 0 else 1 - k['pile']); w = 2.3 * b * (1 + .083 * (c * 5 % 7)); L = 1 / (nn * w)
        for s, ax in ((w, 0), (L, 1)):
            for h in (1, 2, 3):
                i = h / s * 2 * half
                if 2 < i < n / 2 - 2: u = int(round(i)); o.append(F[n // 2 + u - 1:n // 2 + u + 2, n // 2 - 1:n // 2 + 2].max() if ax == 0 else F[n // 2 - 1:n // 2 + 2, n // 2 + u - 1:n // 2 + u + 2].max())
    return np.array(o)
def old_block(half, n, seed=1):
    """The first pass: one 64 m block side by side (its size law and copying, without its packing)."""
    g = np.random.default_rng(seed); L = 64.; r = .16 * (1 - g.random(9000) * (1 - (.16 / 5)**1.9))**(-1 / 1.9); x, y = g.uniform(0, L, (2, 9000)); k = np.arange(-int(half / L) - 1, int(half / L) + 1); gx, gy = np.meshgrid(k, k); return raster((x[:, None] + gx.ravel() * L).ravel(), (y[:, None] + gy.ravel() * L).ravel(), np.repeat(r, gx.size), half, n)
def sheet(M, F, A, half, fn, title):
    from PIL import Image
    n = len(M); g = lambda x: (np.clip(x, 0, 1)**(1 / 2.2) * 255).astype(np.uint8); from scipy.ndimage import gaussian_filter as G
    B = G(M - M.mean(), 3.); B = .5 + 30 * .01 * B / B.std() ; c = n // 2; z = c // 2; Q = np.clip(np.log(np.maximum(F[c - z:c + z, c - z:c + z], 1e-3)) / 6 + .35, 0, 1); q = A[n - c:n + c, n - c:n + c] * 30 * .03 + .5; e = lambda x: np.asarray(Image.fromarray(g(x)).resize((800, 800), Image.LANCZOS)); im = np.zeros((1600, 1600), np.uint8); im[:800, :800] = e(M.T[::-1]); im[:800, 800:] = e(np.clip(B, 0, 1).T[::-1]); im[800:, :800] = e(Q.T[::-1]); im[800:, 800:] = e(np.clip(q, 0, 1).T[::-1]); Image.fromarray(np.dstack([im] * 3)).save(fn); print(title, fn)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); half, n = 256., 1024
    for k in sys.argv[2:] or list(AT) + ['old']:
        if k == 'old': M = old_block(half, n); K = None
        else:
            h = half * (1 if k not in ('C', 'CD') else 1); K, b = field(k, h, steps=10); M = raster(b['p'][:, 0], b['p'][:, 1], b['r'] * np.sqrt(K[15]), h, n)
        d, F, A = peaks(M, half); l = lanes(K, k, F, half) if K is not None else np.zeros(1); print(f'{k:7s} cover {M.mean():.3f}  strongest spectral cell {d["spec"]:.1f} x surroundings (chance {d["expect"]:.1f}, period {d["at"]:.1f} m)  at own cell sizes max {l.max():.1f} of {len(l) * 9} cells  autocorrelation beyond 60 m max {d["auto"]:.3f} at {d["autoat"]:.0f} m (rms {d["autostd"]:.3f})', flush=True); sheet(M, F, A, half, f'{out}/norepeat-{k}.png', k)
