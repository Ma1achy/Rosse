"""CPU study on depth-resolved marches captured by segs.js. Arrays are [segment, y, x, (r, g, b, tau_V)]."""
import json, os
import numpy as np
from scipy import ndimage as ndi
ROOT = '$LAB/tmp/bakeoff/frustum-rate/'
W, H, w, h, K = 3024, 1890, 1512, 945, 16

def meta(view): return json.load(open(f'{ROOT}planes/segs-{view}.json'))
CROP = [372, 232, 768, 480]
def load(view, k, kind, crop=None):
    """Mapped, so only the crop is read. Crops are in the march grid of the whole frame."""
    crop = crop or CROP; X, Y, WW, HH = meta(view)['crop']; x, y, ww, hh = crop; ch = 1 if kind == 'steps' else 4
    a = np.memmap(f'{ROOT}planes/{view}-{k}-{kind}.f32', 'f4', 'r', shape=(K, HH, WW, ch))[:, y - Y:y - Y + hh, x - X:x - X + ww]
    a = np.array(a); return a[..., 0] if ch == 1 else a
def rgba(view, k, kind='one', crop=None):
    x, y, ww, hh = crop or CROP; return np.array(np.memmap(f'{ROOT}planes/{view}-{k}-{kind}.rgba', 'u1', 'r', shape=(H, W, 4))[2 * y:2 * (y + hh), 2 * x:2 * (x + ww), :3])

def compose(seg, kext, first=0, last=K):
    """Front to back: light leaving segments [first, last) and their column."""
    E = np.zeros(seg.shape[1:3] + (3,), 'f4'); tau = np.zeros(seg.shape[1:3], 'f4')
    for j in range(first, last):
        E += np.exp(-np.minimum(kext * tau[..., None], 60)) * seg[j, ..., :3]; tau += seg[j, ..., 3]
    return E, tau
def over(near, far, kext):
    """Near (E, tau) over far."""
    return near[0] + np.exp(-np.minimum(kext * near[1][..., None], 60)) * far[0], near[1] + far[1]
T3 = np.array([1, 2, 1], 'f4') / 4
def tent(a): return ndi.convolve1d(ndi.convolve1d(a, T3, axis=0, mode='nearest'), T3, axis=1, mode='nearest')

def coarse(E, tau, b, kv, phases=1, order=1):
    """What a pass on a b x b grid gives every texel: `phases` rays of each block averaged, then interpolated.
    Transmittance is averaged and interpolated, not optical depth, so light behind is right on average."""
    if b == 1: return E, tau
    a = np.concatenate([E, np.exp(-kv * tau)[..., None]], -1); hh, ww = tau.shape
    p = np.pad(a, ((0, -hh % b), (0, -ww % b), (0, 0)), mode='edge')
    B = p.reshape(p.shape[0] // b, b, p.shape[1] // b, b, 4)
    # rays of a block, spread evenly: the first is nearest the block's centre
    sites = {1: [(.5, .5)], 2: [(.25, .75), (.75, .25)], 4: [(.25, .25), (.25, .75), (.75, .25), (.75, .75)]}[phases]
    g = 0
    for sy, sx in sites: g = g + B[:, min(int(sy * b), b - 1), :, min(int(sx * b), b - 1)]
    g = g / len(sites)
    cy = np.mean([min(int(s[0] * b), b - 1) for s in sites]); cx = np.mean([min(int(s[1] * b), b - 1) for s in sites])
    yy = (np.arange(hh) - cy) / b; xx = (np.arange(ww) - cx) / b
    f = resample(g, yy, xx)
    return f[..., :3], -np.log(np.maximum(f[..., 3], 1e-30)) / kv
def resample(g, yy, xx):
    def axis(a, u, ax):
        n = a.shape[ax]; u = np.clip(u, 0, n - 1); i = np.minimum(u.astype(int), max(n - 2, 0)); f = (u - i).astype('f4')
        s = [1] * a.ndim; s[ax] = -1; f = f.reshape(s)
        return np.take(a, i, ax) * (1 - f) + np.take(a, np.minimum(i + 1, n - 1), ax) * f
    return axis(axis(g, yy, 0), xx, 1)

KPC = 4.727272727272727
def cubic(g, yy, xx):
    """Catmull-Rom, held inside the four nearest values so it cannot ring."""
    def axis(a, u, ax):
        n = a.shape[ax]; u = np.clip(u, 0, n - 1); i = np.floor(u).astype(int); f = u - i; sh = [1] * a.ndim; sh[ax] = -1; out = 0
        W4 = (-.5 * f + f * f - .5 * f ** 3, 1 - 2.5 * f * f + 1.5 * f ** 3, .5 * f + 2 * f * f - 1.5 * f ** 3, -.5 * f * f + .5 * f ** 3); p = [np.take(a, np.clip(i + o, 0, n - 1), ax) for o in (-1, 0, 1, 2)]
        for q, c in zip(p, W4): out = out + q * c.reshape(sh).astype('f4')
        return np.clip(out, np.minimum(p[1], p[2]), np.maximum(p[1], p[2]))
    return axis(axis(g, yy, 0), xx, 1)
def share(E, tau, b, kv, box=False, order=1, corner=(0, 0)):
    """One ray per b x b block at a fixed site; `box` gives the ray the mean of its block (dust filtered to the wide ray)."""
    if b == 1: return E, tau
    a = np.concatenate([E, np.exp(-kv * tau)[..., None]], -1); hh, ww = tau.shape; o = (b - 1) // 2
    if box:
        n = b if b % 2 else b; a = ndi.uniform_filter1d(ndi.uniform_filter1d(a, n, axis=0, mode='nearest'), n, axis=1, mode='nearest')
    y0, x0 = ((o - corner[1]) % b, (o - corner[0]) % b); g = a[y0::b, x0::b]; f = (cubic if order == 3 else resample)(g, (np.arange(hh) - y0) / b, (np.arange(ww) - x0) / b)
    return f[..., :3], -np.log(np.maximum(f[..., 3], 1e-30)) / kv
def graded(seg, kext, radii, cuts, corner=(0, 0), **o):
    """cuts = [(kpc, block)]: every ray to the first distance, then one per block x block. Composed front to back."""
    kv = float(kext.mean()); js = [0] + [int(np.argmin(np.abs(np.array(radii) * KPC - d))) + 1 for d, _ in cuts] + [K]; bs = [1] + [b for _, b in cuts]; a = compose(seg, kext, 0, js[1])
    for i in range(1, len(bs)): a = over(a, share(*compose(seg, kext, js[i], js[i + 1]), bs[i], kv, corner=corner, **o), kext)
    return a
def work(steps, radii, cuts):
    s = steps.sum((1, 2)); s = s / s.sum(); js = [0] + [int(np.argmin(np.abs(np.array(radii) * KPC - d))) + 1 for d, _ in cuts] + [K]; bs = [1] + [b for _, b in cuts]
    return float(sum(s[js[i]:js[i + 1]].sum() / bs[i] ** 2 for i in range(len(bs))))
def blocks(a, ref, b, corner=(0, 0)):
    """Does the error follow the block grid? Mean |second difference| of the error by column within a block, spread over its mean (0 = no grid)."""
    e = (a - ref).mean(-1); r = []
    for ax in (0, 1):
        d = np.abs(np.diff(e, 2, axis=ax)).mean(1 - ax); n = d.size // (2 * b) * 2 * b; p = d[:n].reshape(-1, 2 * b).mean(0); r.append(float(p.std() / max(p.mean(), 1e-9)))
    return max(r)

def upsample(E):
    """The raster's bilinear read at display pixels."""
    hh, ww = E.shape[:2]
    return resample(E, np.arange(2 * hh) * .5 - .25, np.arange(2 * ww) * .5 - .25)

def score(a, ref):
    e = np.abs(a - ref).max(-1); return dict(med=float(np.median(e)), p90=float(np.percentile(e, 90)), p99=float(np.percentile(e, 99)), over2=float((e > 2).mean()), over4=float((e > 4).mean()), bias=float((a - ref).mean()))
def show(s): return f"{s['med']:.1f}/{s['p99']:.1f}/{100*s['over2']:.1f}%/{100*s['over4']:.1f}% bias {s['bias']:+.2f}"
def bands(a, ref):
    """Texture contrast against the reference at 2-4, 4-8, 8-16 display pixels (luma)."""
    out = []; la, lr = a.mean(-1), ref.mean(-1)
    for s in (1, 2, 4):
        f = lambda x: ndi.gaussian_filter(x, s) - ndi.gaussian_filter(x, 2 * s)
        x, y = f(la), f(lr); out.append(float((x * y).sum() / max((y * y).sum(), 1e-9)))
    return out
def group_use(steps, gw=16, gh=2):
    """Lane use of whole SIMD groups: steps taken / (lanes x longest ray)."""
    hh, ww = steps.shape[0] // gh * gh, steps.shape[1] // gw * gw
    b = steps[:hh, :ww].reshape(hh // gh, gh, ww // gw, gw).swapaxes(1, 2).reshape(-1, gh * gw)
    return float(b.sum() / (b.max(1) * gh * gw).sum())

def scale(m, k, crop=None):
    """Detector-plane units of the raster: per unit source area and ray obliquity."""
    crop = crop or CROP; c = m['camera'][k]; f = c['focal']; yy, xx = np.mgrid[crop[1]:crop[1] + crop[3], crop[0]:crop[0] + crop[2]]
    dl = np.sqrt(((2 * xx + 1 - c['cx']) / f) ** 2 + ((2 * yy + 1 - c['cy']) / f) ** 2 + 1)
    return (c['area'] / dl ** 3).astype('f4')[..., None]

class Display:
    """8-bit levels from march light: channel gains and a tone scale on the mean, fitted to the renderer's own frame.
    Point stars and glare are left out, which makes errors look slightly larger than on screen."""
    def __init__(s, U, D):
        D = D.astype('f4'); quiet = np.abs(D - ndi.median_filter(D[..., 1], 5)[..., None]).max(-1) < 8
        ok = np.flatnonzero(quiet & (D.max(-1) < 252) & (D.min(-1) > 1) & (U.min(-1) > 0)); ok = np.random.RandomState(0).choice(ok, min(400000, ok.size), replace=False)
        L = np.where(D / 255 <= .04045, D / 255 / 12.92, ((D / 255 + .055) / 1.055) ** 2.4).reshape(-1, 3)[ok]; X = U.reshape(-1, 3)[ok]; I = X.mean(1)
        r = L / X; s.c = np.median(r / r.mean(1, keepdims=True), 0); s.c /= s.c.mean()
        g = (r / s.c).mean(1); e = np.unique(np.percentile(I, np.linspace(0, 100, 60)))
        b = np.digitize(I, e[1:-1]); s.x = np.log([np.median(I[b == i]) for i in range(len(e) - 1)]); s.y = np.array([np.median(g[b == i]) for i in range(len(e) - 1)])
        s.resid = float(np.median(np.abs(s(X[None])[0] - D.reshape(-1, 3)[ok])))
    def __call__(s, U):
        I = np.maximum(U.mean(-1), 1e-20); L = np.clip(U * (s.c * np.interp(np.log(I), s.x, s.y)[..., None]), 0, 1).astype('f4')
        return 255 * np.where(L <= .0031308, 12.92 * L, 1.055 * np.maximum(L, 1e-9) ** (1 / 2.4) - .055)
