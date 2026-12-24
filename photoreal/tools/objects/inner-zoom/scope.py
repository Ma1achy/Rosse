"""Light microscopes. Living things are nearly clear: what is seen is light bent (phase), taken away (pigment) or thrown aside (edges). Makers add optical path and pigment at a depth; the optics turns that into the picture of the chosen instrument, blurred by the true limit of light and by defocus."""
import math
import numpy as np
from dense import blur, counts
from matter import u01, h32
LAM = np.array([.610, .550, .465])     # um, the three bands
GREEN = np.array([.42, .10, .95])      # share of light one um of chloroplast takes, red green blue (chlorophyll a and b with carotenoids; PRIOR)
GOLD = np.array([.16, .30, .95])       # fucoxanthin and chlorophyll of diatoms
RED = np.array([.10, .75, .55]); CYAN = np.array([.60, .22, .40]); DUST = np.array([.35, .5, .75])
class View:
    def __init__(s, field, W, H, na=.8, planes=5, deep=20.):
        """field: um across. deep: half depth in um covered by the planes."""
        s.field, s.W, s.H, s.px, s.na = field, W, H, field / W, na; s.z = np.linspace(-deep, deep, planes) if planes > 1 else np.zeros(1); n = len(s.z); s.phase = np.zeros((n, H, W)); s.take = np.zeros((n, H, W, 3)); s.glow = np.zeros((n, H, W, 3)); s.haze = np.zeros((n, H, W))
    def at(s, x, y, a, r, z=0.):
        """Window and local axes (um) of a thing at x, y turned by a, reaching r. None if out of sight."""
        cx, cy = s.W / 2 + x / s.px, s.H / 2 - y / s.px; R = r / s.px + 2; x0, x1, y0, y1 = max(0, int(cx - R)), min(s.W, int(cx + R) + 1), max(0, int(cy - R)), min(s.H, int(cy + R) + 1)
        if x0 >= x1 or y0 >= y1: return None
        X, Y = np.meshgrid((np.arange(x0, x1) + .5 - cx) * s.px, (cy - np.arange(y0, y1) - .5) * s.px); c, q = math.cos(a), math.sin(a); return (slice(y0, y1), slice(x0, x1)), X * c + Y * q, Y * c - X * q, int(np.argmin(np.abs(s.z - z)))
    def add(s, w, dn, t, pig=None, amount=1., haze=0., glow=None):
        """t: thickness map, um; dn: index over water; pig: loss by band for one um."""
        sl, _, _, k = w; s.phase[k][sl] += dn * t
        if pig is not None: s.take[k][sl] += (t * amount)[..., None] * pig; haze = haze or .22 * amount      # packed membranes throw light aside
        if haze: s.haze[k][sl] += haze * t
        if glow is not None: s.glow[k][sl] += t[..., None] * glow
    def psf(s, z, lam): sharp = .21 * lam / s.na; wide = abs(z) * math.tan(math.asin(min(s.na / 1.33, .95))) * .42; return math.hypot(sharp, wide) / s.px
    def picture(s, mode, focus=0., per=700, seed=1, gain=1.):
        out = np.zeros((s.H, s.W, 3)); 
        if mode == 'glow':
            for k, z in enumerate(s.z):
                for b in range(3): out[..., b] += blur(s.glow[k][..., b], s.psf((z - focus) * .4, LAM[b]))
            out = out * gain; return np.clip(counts(1 - np.exp(-out), per, seed), 0, 1)
        T = np.ones((s.H, s.W, 3)); D = np.zeros((s.H, s.W, 3)); S = np.zeros((s.H, s.W, 3))
        for k, z in enumerate(s.z):
            if not (s.phase[k].any() or s.take[k].any()): continue
            for b, lam in enumerate(LAM):
                q = s.psf(z - focus, lam); ph = blur(s.phase[k], q); gy, gx = np.gradient(ph, s.px); T[..., b] *= np.exp(-blur(s.take[k][..., b], q)); D[..., b] += (gx * .8 + gy * .6) / lam
                raw = s.phase[k]; ry, rx = np.gradient(raw, s.px); e = 1.6 * np.minimum(np.sqrt(rx * rx + ry * ry) / lam, 1.6) ** 1.5; S[..., b] += blur(e * (.55 / lam) ** .5, q) + blur(s.haze[k], q) * (.55 / lam) ** 2
        if mode == 'bright': lap = sum(np.gradient(np.gradient(s.phase.sum(0), s.px, axis=i), s.px, axis=i) for i in (0, 1)); out = T * np.clip(1 - .05 * gain * blur(lap, s.psf(.6, .55))[..., None], .3, 1.6) * np.array([.93, .915, .86])
        if mode == 'dic': out = T * np.clip(.52 + .48 * np.tanh(.95 * gain * D), 0, 1.2) * np.array([.95, .945, .92])
        if mode == 'dark': out = 1 - np.exp(-gain * (S * T ** 1.2 + .004)); out = out * np.array([1., .97, .9])
        return np.clip(counts(out, per, seed), 0, 1)
def ball(x, y, a, b=None):
    """Thickness of an egg of half axes a, b, seen from above; its third axis is b."""
    b = b or a; q = 1 - (x / a) ** 2 - (y / b) ** 2; return 2 * b * np.sqrt(np.maximum(q, 0))
def rod(x, y, L, r):
    """Thickness of a round-ended rod along x."""
    d2 = np.maximum(np.abs(x) - L, 0) ** 2 + y * y; return 2 * np.sqrt(np.maximum(r * r - d2, 0))
def shell(t, hollow): return t - hollow
def soft(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lattice_noise(x, y, s):
    """Smooth value noise by cell address, -1..1, whole arrays."""
    i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); u, v = x - i, y - j; u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10); h = lambda a, b: vhash(a, b, s) * 2 - 1; return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v
def vhash(*w):
    """The shared hash for whole arrays, 0..1."""
    M = np.uint64(0xffffffff); h = np.uint64(0x9e3779b9); w = np.broadcast_arrays(*[np.asarray(a, np.int64) for a in w])
    with np.errstate(over='ignore'):
        for v in w: h = (h ^ (v.astype(np.uint64) & M)) * np.uint64(0x85ebca6b) & M; h ^= h >> np.uint64(13); h = h * np.uint64(0xc2b2ae35) & M; h ^= h >> np.uint64(16)
        h = (h ^ (h >> np.uint64(15))) * np.uint64(0x2c1b3c6d) & M; h ^= h >> np.uint64(13)
    return (h.astype(np.float64) + .5) / 4294967296
def fbm(x, y, s, n=5, fp=0., H=.8):
    v, a = 0., 1.; f = 1.
    for o in range(n):
        if fp and 1 / f < 2 * fp: break
        v = v + a * lattice_noise(x * f + 13.7 * o, y * f + 5.3 * o, s + o); a *= .5 ** H; f *= 2
    return v
def cells(x, y, s, jitter=.9, hexa=False):
    """Nearest and next seeded point on a unit grid: distances, address, and the vector to the nearest."""
    if hexa: y = y / .866                                                   # rows shifted by half: six neighbours each
    i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); d1 = np.full(x.shape, 9.); d2 = d1.copy(); I, J = i.copy(), j.copy(); vx, vy = np.zeros_like(d1), np.zeros_like(d1)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            px, py = i + a + .5 + jitter * (vhash(i + a, j + b, s) - .5) + (.5 * ((j + b) % 2) - .25 if hexa else 0), j + b + .5 + jitter * (vhash(i + a, j + b, s + 1) - .5); d = np.hypot(px - x, (py - y) * (.866 if hexa else 1)); n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); I, J = np.where(n, i + a, I), np.where(n, j + b, J); vx, vy = np.where(n, x - px, vx), np.where(n, (y - py) * (.866 if hexa else 1), vy); d1 = np.where(n, d, d1)
    return d1, d2, I, J, vx, vy

def relief(h, px, per=120, seed=1, side=.55, deep=1.):
    """A height map (same unit as px) under a scanning electron beam: tilt, thin edges, the detector's side, hollows that keep their electrons. The cheap form of sem() in draw/sand.cpp."""
    gy, gx = np.gradient(h, px); c = 1 / np.sqrt(1 + gx * gx + gy * gy); t = np.minimum(1 / c, 3.4) - 1; lit = .5 + .5 * (-gx * .75 + gy * .55 + .4) * c; occ = 1.
    for r, w in ((3, .5), (9, .7), (28, .8)): occ = occ * np.clip(1 - w * deep * np.maximum(blur(h, r) - h, 0) / (r * px * 1.3 + 1e-12), .12, 1); 
    edge = np.maximum(h - blur(h, 1.6), 0) / px; a = (.30 + .30 * t + side * lit * .6 + .28 * np.minimum(edge, 1.2)) * occ; a = counts(blur(a, .55) / np.median(a), per, seed); s = max((np.percentile(a, 90) - np.percentile(a, 10)) / 2.56, .05); return np.clip(.42 + (a - 1) * min(.19 / s, 1.6), 0, 1)[..., None] * np.array([1, 1, .985])
