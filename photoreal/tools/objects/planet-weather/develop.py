"""Film: python3 develop.py in.raw out.png [stops] [warm]. One light-meter rule and the curve of ../terrain/exposure.ts; glare of an eye or lens from true brightness."""
import sys, numpy as np
from PIL import Image
def load(p):
    b = open(p, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); m = np.frombuffer(b[8:44], '<f4'); return np.frombuffer(b[44:], '<f4').reshape(h, w, 4), m
def glare(a):
    h, w, _ = a.shape; H, W = 2 * h, 2 * w; y = np.fft.fftfreq(H)[:, None] * H; x = np.fft.fftfreq(W)[None] * W; r2 = x * x + y * y; s = w / 1600
    k = 0.965 * (r2 == 0) + 0.035 * (lambda q: q / q.sum())(1 / (r2 + (2.0 * s) ** 2) ** 1.25); F = np.fft.rfft2(k); o = np.empty_like(a)
    for c in range(3):
        p = np.pad(a[..., c], ((0, H - h), (0, W - w)), mode='symmetric'); o[..., c] = np.fft.irfft2(np.fft.rfft2(p) * F, s=(H, W))[:h, :w]
    return np.maximum(o, 0)
def calm(a):
    """Single grains of the sampler: a pixel brighter or darker than all but one of its eight neighbours is brought to them. Shapes two pixels wide are untouched."""
    l = a @ np.array([.2126, .7152, .0722]); p = np.pad(l, 1, mode='edge'); h, w = l.shape; n = np.sort(np.stack([p[1 + y:1 + y + h, 1 + x:1 + x + w] for y in (-1, 0, 1) for x in (-1, 0, 1) if x or y]), 0); return a * (np.clip(l, n[1], n[6]) / np.maximum(l, 1e-9))[..., None]
def film(img, m, stops=0.0, adapt=0.0):
    adapt = adapt or float(m[7])   # white balance the picture asks for: a camera set for the light of the scene
    lum = np.array([.2126, .7152, .0722]); sun, sky, s = m[:3], m[3:6], m[6]; card = (sun @ lum * max(s, 0.5) + sky @ lum * np.pi) / np.pi / 1.5; a = np.minimum(img[..., :3], 60 * card).astype(np.float64); a = glare(calm(a)) / card * 2 ** stops   # no extra light: the ground is what the meter's rule was made for

    if adapt: t = sun * max(s, 0.5) + sky * np.pi; g = (t / (t @ lum)); a = a / g ** adapt
    y = (a @ lum)[..., None]; q = 1.06 * a * a / (a + 0.012); f = np.where(q < .30, q, .30 + .70 * (1 - np.exp(-(q - .30) / .70))); y2 = f @ lum; f = f + 0.0 * y; v = np.clip(f, 0, 1); v = np.where(v <= .0031308, 12.92 * v, 1.055 * v ** (1 / 2.4) - .055)
    d = np.random.default_rng(1).random(v.shape) - .5; return np.clip(v * 255 + d + .5, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    im, m = load(sys.argv[1]); Image.fromarray(film(im, m, float(sys.argv[3]) if len(sys.argv) > 3 else 0, float(sys.argv[4]) if len(sys.argv) > 4 else 0)).save(sys.argv[2])
