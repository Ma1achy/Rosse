"""Light to picture, like a camera: linear light, wide glare from its true brightness, exposure, a film-like curve.
python3 develop.py IN.lin OUT.png [--ev 0] [--glare 1] [--stars 1]. Exposure defaults to a sunlit-white meter reading."""
import sys, zlib, numpy as np
from PIL import Image
def load(p):
    b = open(p, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); return np.frombuffer(b[8:], '<f4').reshape(h, w, 4).astype(np.float64)
def psf(n, px, strength):
    """Lens and eye scatter: a share of light spread as 1/theta^2 and wider, on top of a sharp core. px: degrees a pixel."""
    y, x = np.indices((n, n)) - n // 2; t = np.hypot(x, y) * px + .35 * px; a = 1 / (t**2 + (1.2 * px)**2)**1.0; b = 1 / (t + .5)**3; k = .55 * a / a.sum() + .45 * b / b.sum(); k *= strength; k[n // 2, n // 2] += 1 - strength; return np.fft.ifftshift(k)
def glare(L, px, strength=.035):
    h, w = L.shape[:2]; n = int(2**np.ceil(np.log2(max(h, w) * 1.5))); F = np.fft.rfft2(psf(n, px, strength)); out = np.empty_like(L[..., :3])
    for c in range(3): out[..., c] = np.fft.irfft2(np.fft.rfft2(L[..., c], (n, n)) * F, (n, n))[:h, :w]
    return np.maximum(out, 0)
def film(x):
    """Per-channel curve: straight through the middle, a long shoulder. Highlights go to white because every layer fills."""
    x = np.maximum(x, 0); return 1 - np.exp(-x**1.38)
def develop(L, ev=0., px=.03, strength=.035, key=None):
    G = glare(L, px, strength); Y = G @ [.2126, .7152, .0722]; k = key or 1.30 / 28000.; x = G * k * 2.**ev; m = np.array([[.90, .08, .02], [.04, .92, .04], [.02, .08, .90]]); return film(x @ m.T)     # slight cross-talk between layers
def detail(L, k):
    """Contrast of small features raised k times over a smooth fit to the disc, as mission teams do for hazy worlds. Always named in the caption."""
    h, w = L.shape[:2]; Y = L[..., 1]; m = Y > .12 * np.percentile(Y, 99); y, x = np.nonzero(m); cx, cy, R = x.mean(), y.mean(), np.sqrt(m.sum() / np.pi); in_ = np.hypot(x - cx, y - cy) < .80 * R; u, v = (x - cx) / R, (y - cy) / R; B = np.stack([u**i * v**j for i in range(7) for j in range(7 - i)], -1); s = np.flatnonzero(in_)[::max(1, in_.sum() // 40000)]; fade = np.clip((.80 - np.hypot(u, v)) / .16, 0, 1)
    for c in range(3): z = np.log(np.maximum(L[y, x, c], 1e-9)); q = np.linalg.lstsq(B[s], z[s], rcond=None)[0]; f = B @ q; L[y, x, c] = np.exp(z + (k - 1) * fade * np.clip(z - f, -.5, .5))
    return L
def srgb(x): x = np.clip(x, 0, 1); return np.where(x < .0031308, 12.92 * x, 1.055 * x**(1 / 2.4) - .055)
def stars(L, px, seed=4):
    """A true-brightness star field behind: counts and colours like the naked-eye sky, in cd/m2 a pixel."""
    r = np.random.default_rng(seed); h, w = L.shape[:2]; area = h * w * px * px; n = r.poisson(area * 41253**-1 * 3.0 * 10**(.49 * 12.5) / 10); m = 12.5 + np.log10(r.random(n) + 1e-12) / .49; lux = 10**(-.4 * (m + 14.18)); om = np.radians(px)**2; T = 10**r.normal(3.80, .14, n); c = np.stack([(T / 6500)**-.9, np.ones(n), (T / 6500)**1.1], -1); c /= (c @ [.2126, .7152, .0722])[:, None]
    x, y = r.random(n) * w, r.random(n) * h; out = np.zeros((h + 2, w + 2, 3)); i, j = x.astype(int), y.astype(int); fx, fy = x - i, y - j
    for a, b, q in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): np.add.at(out, (j + b, i + a), (lux / om * q)[:, None] * c)
    return L[..., :3] + out[:h, :w] * L[..., 3:]
if __name__ == '__main__':
    a = sys.argv; g = lambda k, d: float(a[a.index(k) + 1]) if k in a else d; L = load(a[1]); L[..., :3] *= g('--gain', 1.)
    if '--add' in a: Q = load(a[a.index('--add') + 1]); L[..., :3] += Q[..., :3] * g('--addgain', 1.)
    if '--detail' in a: L = detail(L, g('--detail', 1.))
    px = g('--px', .03); L3 = stars(L, px) if g('--stars', 1) else L[..., :3]; im = srgb(develop(L3, g('--ev', 0.), px, g('--glare', .035)))
    r = np.random.default_rng(0); Image.fromarray(np.clip(im * 255 + r.random(im.shape) - .0, 0, 255).astype('u1')).save(a[2])
