"""Light to picture, like a camera. python3 develop.py IN.lin OUT.png [--ev 0] [--wb 1.05] [--auto 0] [--curve film]
Exposure: a level white card in the same light lands just under white, as a light meter would set it; --auto 1 meters the picture instead
(night, under water). Lens and eye spread a small share of all light widely, from its true brightness. Then a film-like curve."""
import sys, numpy as np
from PIL import Image
def load(p):
    b = open(p, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); m = np.frombuffer(b[8:24], '<f4'); return np.frombuffer(b[24:], '<f4').reshape(h, w, 3), m[:3], float(m[3])
def glare(L, px, share):
    h, w = L.shape[:2]; n = int(2 ** np.ceil(np.log2(max(h, w) * 1.3))); y, x = np.indices((n, n), dtype='f4') - n // 2; t = np.hypot(x, y) * px
    k = .5 / (t**2 + (1.3 * px)**2) / (1 / (t**2 + (1.3 * px)**2)).sum() + .5 / (t + .6)**3 / (1 / (t + .6)**3).sum(); K = np.fft.rfft2(np.fft.ifftshift(k)); o = np.empty((h, w, 3), 'f4')
    for c in range(3): o[..., c] = np.fft.irfft2(np.fft.rfft2(np.pad(L[..., c], ((0, n - h), (0, n - w)), mode='edge')) * K, (n, n))[:h, :w]
    return L * (1 - share) + share * np.maximum(o, 0)
def film(x):
    """Straight through the middle, a long shoulder: grey .18 to .17, a white card to .62 (screen .81), eight times white to .95."""
    a = np.maximum(x, 0)**1.35; return a / (a + .50)
def develop(L, card, px, ev=0., wb=1.05, auto=False, share=.03, fixed=None):
    G = glare(L, px, share); Y = G @ np.array([.2126, .7152, .0722], 'f4'); cy = float(card @ [.2126, .7152, .0722])
    # a camera does not follow the card alone: bright sky or sparkle that fills the frame pulls it down
    cy = max(cy, np.percentile(Y, 90) / 2.6)
    if auto: cy = max(np.percentile(Y, 50) / .16, np.percentile(Y, 98) / 1.1)
    if fixed is not None: cy = fixed.setdefault('cy', cy)   # one exposure for a whole clip
    bal = (cy / np.maximum(card * (cy / float(card @ [.2126, .7152, .0722])), 1e-30))**wb; x = G * (.80 * 2.**ev / cy) * bal; m = np.array([[.93, .055, .015], [.03, .94, .03], [.015, .065, .92]], 'f4'); y = np.clip(film(x @ m.T), 0, 1)
    return np.where(y < .0031308, 12.92 * y, 1.055 * y**(1 / 2.4) - .055)
if __name__ == '__main__':
    a = sys.argv; g = lambda k, d: float(a[a.index(k) + 1]) if k in a else d
    def one(i, o): L, card, px = load(i); im = develop(L, card, px, g('--ev', 0.), g('--wb', 1.05), g('--auto', 0) > 0); r = np.random.default_rng(0); Image.fromarray(np.clip(im * 255 + r.random(im.shape), 0, 255).astype('u1')).save(o)
    if a[1] == '--clip':   # frames IN-0000.lin ... to OUT-0000.png, all exposed like the first
        import glob; keep = {}; r = np.random.default_rng(0)
        for f in sorted(glob.glob(a[2] + '-????.lin')): L, card, px = load(f); im = develop(L, card, px, fixed=keep); Image.fromarray(np.clip(im * 255 + r.random(im.shape), 0, 255).astype('u1')).save(a[3] + f[-9:-4] + '.png')
    else: one(a[1], a[2])
