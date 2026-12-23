"""The versions A to F on marched light, and what each needs. CPU reference, NumPy.

Lengths are screen pixels. A picture is (h, w, bands). A spread is (bands, n, n), n odd, on a lattice `SUB` times finer than
the pixel, each band summing to 1, and holds the optics alone: the pixel's own box is applied once, by `with_pixel`.
A `field` answers rays: field(x, y, phase) -> light at continuous screen positions, so methods never see more than real rays do.

  today      A: one jittered ray per s x s block, bilinear step up, then the whole spread
  aimed      B: every pixel aims its own rays by the spread, weights carry the colours, no later blur
  spread     C: every ray is added to the pixels around it with the spread as kernel, divided by the weight that arrived
  (D is C with a field filtered to the blur: the caller passes that field)
  corewing   E: C with the core, the wings by a coarse blur
  shared     H: C with the stars' small spot, then the finishing blur of F over everything
  split      F: today's rays and step up, then only the part B of the spread that these have not yet done, P = A * B
"""
import numpy as np
from scipy.fft import rfft2, irfft2, next_fast_len
from scipy.ndimage import map_coordinates
SUB = 4
LUMA = np.array([.2126, .7152, .0722])

# ---------------------------------------------------------------- spreads
def lattice(r, sub=SUB):
    a = np.arange(-r * sub, r * sub + 1) / sub
    return np.meshgrid(a, a, indexing='ij')
def unit(k): return k / k.sum((-1, -2), keepdims=True)
def gaussian(fwhm, r, sub=SUB):
    y, x = lattice(r, sub); s = np.maximum(np.atleast_1d(fwhm), 1e-3) / 2.3548200450309493
    return unit(np.stack([np.exp(-.5 * (x * x + y * y) / q ** 2) for q in s]))
def moffat(fwhm, r, beta=2.5, sub=SUB):
    y, x = lattice(r, sub); out = []
    for f in np.atleast_1d(fwhm):
        a = f / 2 / np.sqrt(2 ** (1 / beta) - 1); out.append((1 + (x * x + y * y) / a ** 2) ** -beta)
    return unit(np.stack(out))
def spiked(fwhm, r, sub=SUB, arms=4, share=.04, halo=.05, core=6.):
    """a diffraction-like spread: Gaussian core, wide halo falling as r^-3, straight spikes. Widths scale with the band."""
    y, x = lattice(r, sub); d = np.hypot(x, y); out = []
    for f in np.atleast_1d(fwhm):
        g = np.exp(-4 * np.log(2) * d ** 2 / f ** 2); g /= g.sum()
        h = (1 + (d / (core * f)) ** 2) ** -1.5; h /= h.sum()
        s = np.zeros_like(d)
        for k in range(arms // 2):
            t = np.pi * (k / (arms / 2) + .25); s += np.exp(-.5 * ((x * np.sin(t) - y * np.cos(t)) / (.3 * f)) ** 2) / (1 + (d / (3 * f)) ** 2)
        s /= s.sum(); out.append((1 - share - halo) * g + halo * h + share * s)
    return unit(np.stack(out))
def box(width, sub=SUB):
    """a box of `width` px on the lattice, ends weighted by overlap"""
    n = int(np.ceil(width * sub / 2 + .5)); a = np.arange(-n, n + 1)
    k = np.clip(width * sub / 2 + .5 - np.abs(a), 0, 1); return k / k.sum()
def outer(*ks):
    k = ks[0]
    for q in ks[1:]: k = np.convolve(k, q)
    return np.outer(k, k)
def spline(sub=SUB):
    """the renderer's star spot, a cubic B-spline (tile-radiative-raster.wgsl stellar_weight), variance 1/3 px^2 an axis"""
    a = np.abs(np.arange(-2 * sub, 2 * sub + 1) / sub); k = np.where(a < 1, 4 - a * a * (6 - 3 * a), np.maximum(2 - a, 0) ** 3); k /= k.sum(); return np.outer(k, k)
def rebuild_kernel(s, tent=False, sub=SUB):
    """what today's rays and step up do before any telescope: the block's box, the bilinear step read at whole pixels (averaged over
    the pixel's place in the block), and on a first frame the 3 x 3 tent"""
    c = np.zeros(4 * s * sub + 1); m = 2 * s * sub
    for i in range(s):
        d = (i + .5) - s / 2; f = abs(d) / s                          # pixel to its block's centre, then to the next one
        for o, w in ((-d, 1 - f), (-d + (s if d > 0 else -s), f)): c[m + int(round(o * sub))] += w / s
    ks = [box(s, sub), c]
    if tent: z = np.zeros(2 * s * sub + 1); z[[0, s * sub, -1]] = .25, .5, .25; ks.append(z)
    return outer(*ks)
def variance(k, sub=SUB):
    """px^2 an axis"""
    r = k.shape[-1] // 2; a = np.arange(-r, r + 1) / sub; k = unit(k); return (k.sum(-1) * a * a).sum(-1)
def with_pixel(P, sub=SUB):
    b = box(1, sub); return np.stack([full(p, np.outer(b, b)) for p in P])
def full(a, b):
    n = a.shape[0] + b.shape[0] - 1; m = next_fast_len(n); return irfft2(rfft2(a, (m, m)) * rfft2(b, (m, m)), (m, m))[:n, :n]
def on_pixels(P, sub=SUB):
    """a lattice kernel read at whole-pixel offsets"""
    c = P.shape[-1] // 2; r = c // sub; i = c + sub * np.arange(-r, r + 1); return unit(P[..., i[:, None], i[None]])
def neff(P, sub=SUB):
    """px^2 over which the spread averages independent light: 1 / integral P^2"""
    return 1 / ((unit(P) ** 2).sum((-1, -2)) * sub * sub)

# ---------------------------------------------------------------- convolution on the pixel grid
def conv(img, K):
    r = K.shape[-1] // 2; h, w = img.shape[:2]; py, px = min(r, h - 1), min(r, w - 1); a = np.pad(img, ((py, py), (px, px), (0, 0)), 'reflect')
    c = K.shape[-1] // 2; K = K[:, c - r:c + r + 1, c - r:c + r + 1]; sh = [next_fast_len(n + 2 * r) for n in a.shape[:2]]; out = np.empty_like(img, dtype=float)
    for b in range(img.shape[2]):
        q = irfft2(rfft2(a[..., b], sh, workers=2) * rfft2(K[b % len(K)], sh, workers=2), sh, workers=2); out[..., b] = q[r + py:r + py + h, r + px:r + px + w]
    return out
def finish(P, A, iters=300, sub=SUB):
    """B >= 0, sum 1, on whole pixels, with A * B nearest P (Richardson-Lucy steps: no inverse, so nothing is ever sharpened).
    A and P on the lattice; returns (bands, n, n) on pixels and the share of a point's light that ends up in the wrong place"""
    r = max(P.shape[-1], A.shape[-1]) // 2; r = -(-r // sub) * sub; n = next_fast_len(4 * r + 1); c = lambda k: np.roll(np.pad(k, ((0, n - k.shape[0]), (0, n - k.shape[1]))), (-(k.shape[0] // 2),) * 2, (0, 1))
    Ah = rfft2(c(A / A.sum())); m = r // sub; g = np.arange(-m, m + 1) * sub; mask = np.zeros((n, n), bool); mask[np.ix_(g % n, g % n)] = True; out, miss = [], []
    for p in np.asarray(P):
        t = np.maximum(c(p / p.sum()), 0); b = np.where(mask, t, 0) + 1e-12 * mask; b /= b.sum()
        for _ in range(iters):
            q = np.maximum(irfft2(rfft2(b) * Ah, (n, n)), 1e-15); b = b * np.maximum(irfft2(rfft2(t / q) * np.conj(Ah), (n, n)), 0); b *= mask; b /= b.sum()
        miss.append(.5 * np.abs(irfft2(rfft2(b) * Ah, (n, n)) - t).sum()); out.append(np.fft.fftshift(b)[np.ix_((g + n // 2) % n, (g + n // 2) % n)] if n % 2 == 0 else b[np.ix_(g % n, g % n)])
    return np.stack(out), np.array(miss)

# ---------------------------------------------------------------- rays
def halton(i, b):
    f, r = 1., 0.
    while i: f /= b; r += f * (i % b); i //= b
    return r
def noise(shape, d, seed=0):
    """a rank for each cell, white on purpose unless a mask is installed (BLUE): (h, w) in [0, 1)"""
    if BLUE is None: return np.random.default_rng((seed, d)).random(shape)
    y, x = np.mgrid[:shape[0], :shape[1]]; o = ((0, 0), (23, 41), (47, 13), (11, 29), (37, 5))[d % 5]; return (BLUE[(y + o[0]) % 64, (x + o[1]) % 64] + .5) / 4096
BLUE = None
def points(shape, frame, seed=0):
    """step phase, x, y of the frame's Halton point turned by the cell's noise (dust-volume-jitter.wgsl)"""
    return [(halton(frame + 1, b) + noise(shape, d, seed)) % 1 for d, b in enumerate((5, 2, 3))]
def cells(h, w, s): return -(-h // s), -(-w // s)
def blocks(field, h, w, s, frame, seed=0):
    """one ray in each s x s block; returns light and places"""
    c = cells(h, w, s); p, u, v = points(c, frame, seed); y, x = np.mgrid[:c[0], :c[1]]; X, Y = (x + u) * s, (y + v) * s; return field(X, Y, p), X, Y

def stepup(V, s, h, w):
    y = (np.arange(h) + .5) / s - .5; x = (np.arange(w) + .5) / s - .5; g = np.meshgrid(y, x, indexing='ij'); return np.stack([map_coordinates(V[..., b], g, order=1, mode='nearest') for b in range(V.shape[-1])], -1)
def tent(a):
    for ax in (0, 1):
        q = np.pad(a, [(1, 1) if i == ax else (0, 0) for i in range(a.ndim)], 'edge'); n = a.shape[ax]; t = lambda i: np.take(q, range(i, i + n), ax); a = .25 * t(0) + .5 * t(1) + .25 * t(2)
    return a
def today(field, P, h, w, s, frames, seed=0, K=None):
    V = np.mean([blocks(field, h, w, s, j, seed)[0] for j in range(frames)], 0)
    if frames < 16: V = tent(V)                                       # the renderer shows every partial mean through the tent
    return conv(stepup(V, s, h, w), on_pixels(with_pixel(P)) if K is None else K)
def split(field, P, h, w, s, frames, seed=0): return today(field, P, h, w, s, frames, seed, finish(with_pixel(P), rebuild_kernel(s, frames < 16))[0])

def aimed(field, P, h, w, s, frames, seed=0, share=True):
    """one ray for every s x s pixels, aimed by the luminance-weighted spread about the block; the bands' spreads become weights on it.
    With one ray a pixel (s = 1) this is B as asked for. Weights are divided out over a pixel's own rays."""
    m = np.tensordot(LUMA if len(P) == 3 else np.full(len(P), 1 / len(P)), with_pixel(P), 1); r = m.shape[0] // 2; Pp = with_pixel(P); c = cells(h, w, s); cy = np.cumsum(m.sum(1)); cx = np.cumsum(m, 1) / np.maximum(m.sum(1, keepdims=True), 1e-300); top = np.zeros((*c, P.shape[0])); bot = np.zeros_like(top); y, x = np.mgrid[:c[0], :c[1]]
    for j in range(frames):
        p, u, v = points(c, j, seed); iy = np.minimum(np.searchsorted(cy, v * cy[-1]), 2 * r); ix = np.minimum((cx[iy] < u[..., None]).sum(-1), 2 * r); g = np.moveaxis(Pp[:, iy, ix], 0, -1) / np.maximum(m[iy, ix], 1e-300)[..., None]
        top += g * field((x + .5) * s + (ix - r) / SUB, (y + .5) * s + (iy - r) / SUB, p); bot += g
    V = top / np.maximum(bot, 1e-9); return V if s == 1 else stepup(V, s, h, w)

def scatter(V, X, Y, h, w, sub, pad):
    """rays put down on the lattice cells they fall in: light and count"""
    z = np.zeros(((h + 2 * pad) * sub, (w + 2 * pad) * sub, V.shape[-1] + 1)); iy = np.floor((Y + pad) * sub).astype(int); ix = np.floor((X + pad) * sub).astype(int); ok = (iy >= 0) & (ix >= 0) & (iy < z.shape[0]) & (ix < z.shape[1]); np.add.at(z, (iy[ok], ix[ok]), np.concatenate([V, np.ones(V.shape[:-1] + (1,))], -1)[ok]); return z
def spread(field, P, h, w, s, frames, seed=0, normalise=True, wing=None):
    """C. Rays beyond the frame's edge are fired too (a margin of the core's reach), so the edge is not dark."""
    Pp = with_pixel(P); r = Pp.shape[-1] // 2; pad = -(-min(r // SUB, 3 * s + 8) // s) * s; z = 0
    for j in range(frames):
        V, X, Y = blocks(lambda x, y, p: field(x - pad, y - pad, p), h + 2 * pad, w + 2 * pad, s, j, seed); z = z + scatter(V, X - pad, Y - pad, h, w, SUB, pad)
    z = z * s * s / frames; o = SUB // 2; core = Pp
    # lattice cell centres sit half a cell off the kernel's own points: average the two nearest, a box of one cell that is part of the scatter
    def put(a, K): q = conv(a, K); q = .25 * (q[o - 1::SUB, o - 1::SUB] + q[o::SUB, o - 1::SUB] + q[o - 1::SUB, o::SUB] + q[o::SUB, o::SUB]) * SUB * SUB; return q[pad:pad + h, pad:pad + w]
    if wing is not None: core = Pp * wing_window(Pp, wing); f = core.sum((1, 2)); core = core / f[:, None, None]
    n = P.shape[0]; top = put(z[..., :n], core); bot = put(np.repeat(z[..., n:], n, -1), core)
    if not normalise: return top
    # where no ray has landed inside the spread yet, a spot as wide as the ray spacing answers
    g = gaussian([1.4 * s] * n, 4 * s)
    out = np.where(bot > .02, top / np.maximum(bot, .02), 0); hole = np.clip(1 - bot / .25, 0, 1)
    if hole.any(): a, b = put(z[..., :n], g), put(np.repeat(z[..., n:], n, -1), g); out = (1 - hole) * np.where(bot > 1e-6, top / np.maximum(bot, 1e-6), 0) + hole * a / np.maximum(b, 1e-9)
    if wing is not None and f.min() < 1 - 1e-6: out = f * out + (1 - f) * conv(out, on_pixels(Pp - core * f[:, None, None]))
    return out
def wing_window(P, R):
    r = P.shape[-1] // 2; a = np.arange(-r, r + 1) / SUB; d = np.hypot(a[:, None], a[None]); t = np.clip((R - d) / (.5 * R) + .5, 0, 1); return t * t * (3 - 2 * t)
def corewing(field, P, h, w, s, frames, seed=0): return spread(field, P, h, w, s, frames, seed, wing=max(4., 2.5 * s))

def shared(field, P, h, w, s, frames, seed=0, eps=.02, spot=None, B=None, early=True):
    """H: C and F in one, for a renderer. Every ray is put down with the stars' own small spot (the cubic spline), the running sum is
    divided by the weight that arrived, and one finishing blur, the same for dust, stars and galaxies, does the rest of the spread.
    A faint wide spot (eps) fills pixels no ray has come near yet; it fades by itself as rays arrive."""
    A = spline() if spot is None else spot; pad = 4 * s; z = 0
    for j in range(frames):
        V, X, Y = blocks(lambda x, y, p: field(x - pad, y - pad, p), h + 2 * pad, w + 2 * pad, s, j, seed); z = z + scatter(V, X - pad, Y - pad, h, w, SUB, pad)
    g = gaussian([1.4 * s], 4 * s)[0]; k = eps * g; r, q = g.shape[0] // 2, A.shape[0] // 2; k[r - q:r + q + 1, r - q:r + q + 1] += A; o = SUB // 2; a = conv(z, k[None]); a = .25 * (a[o - 1::SUB, o - 1::SUB] + a[o::SUB, o - 1::SUB] + a[o - 1::SUB, o::SUB] + a[o::SUB, o::SUB])
    I = (a[..., :-1] / np.maximum(a[..., -1:], 1e-12))[pad:pad + h, pad:pad + w]
    if frames < 3 and early:              # too few rays to stand alone: today's tent of the first frame, whole and then half
        t = stepup(tent(blocks(field, h, w, s, 0, seed)[0]), s, h, w); I = t if frames == 1 else .5 * (I + t)
    return conv(I, finish(with_pixel(P), A)[0] if B is None else B)

VERSIONS = dict(A=today, B=aimed, C=spread, E=corewing, F=split, H=shared)

# ---------------------------------------------------------------- truth and scores
class Dense:
    """light known on a lattice of `sub` points a pixel (rows, cols, bands), first point at (origin + .5/sub); answers rays by its nearest point"""
    def __init__(s, L, sub, margin=0): s.L, s.sub, s.m = np.asarray(L, float), sub, margin; s.h = L.shape[0] // sub - 2 * margin; s.w = L.shape[1] // sub - 2 * margin
    def __call__(s, X, Y, p=None):
        q = s.sub; n = s.L.shape; f = lambda a, k: np.clip(a, 0, k - 1); return s.L[f(np.floor((np.asarray(Y) + s.m) * q).astype(int), n[0]), f(np.floor((np.asarray(X) + s.m) * q).astype(int), n[1])]
    def truth(s, P):
        """all the light there is, under the spread and the pixel's box"""
        q = s.sub; assert SUB % q == 0; k = SUB // q; r = P.shape[-1] // 2 // k * k; c = P.shape[-1] // 2; b = box(1, q); K = np.stack([full(p, np.outer(b, b)) for p in unit(P[:, c - r:c + r + 1:k, c - r:c + r + 1:k])]); I = conv(s.L, K); o = q // 2
        I = I[o::q, o::q] if q % 2 else .25 * (I[o - 1::q, o - 1::q] + I[o::q, o - 1::q] + I[o - 1::q, o::q] + I[o::q, o::q]); m = s.m; return I[m:m + s.h, m:m + s.w]
def error(I, T, cut=8):
    """rms of the difference over the mean of the truth, all bands"""
    c = slice(cut, -cut or None); d = I[c, c] - T[c, c]; return float(np.sqrt((d ** 2 / T[c, c].mean((0, 1)) ** 2).mean()))
