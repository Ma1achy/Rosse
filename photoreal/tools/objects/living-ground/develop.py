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
def local(a, amount):
    """What a camera's shadow setting does: the large-scale brightness (edge-keeping blur of the log, two sizes) is pressed toward its middle, fine contrast is kept."""
    l = np.log2(np.maximum(a @ np.array([.2126, .7152, .0722]), 1e-4)); h, w = l.shape; k = max(1, w // 400); L = l[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k).mean((1, 3))
    r = max(3, w // k // 22); m = blur(L, r); v = np.maximum(blur(L * L, r) - m * m, 0); A = v / (v + 0.9); ga, gb = blur(A, r), blur(m * (1 - A), r); up = lambda x: np.asarray(Image.fromarray(x.astype(np.float32)).resize((w, h), Image.BICUBIC)); b = up(ga) * l + up(gb); mid = np.log2(0.16)
    return a * (2 ** (np.clip(mid - b, 0, 5) * amount - np.clip(b - mid - 1.5, 0, 6) * amount * 0.5))[..., None]
def blur(x, r):
    for ax in (0, 1):
        p = np.pad(x, [(r + 1, r) if q == ax else (0, 0) for q in (0, 1)], mode='edge'); c = np.cumsum(p, ax); n = x.shape[ax]; x = (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, np.arange(n), ax)) / (2 * r + 1)
    return x
def heat(img, lo, hi):
    """Thermal infrared: brightness temperature in Celsius (the first channel) from black, cold, to white, warm."""
    t = np.clip((img[..., 0] - lo) / (hi - lo), 0, 1); c = np.stack([np.interp(t, [0, .25, .5, .75, 1], k) for k in ([4, 60, 176, 240, 255], [4, 24, 48, 140, 250], [16, 110, 96, 30, 210])], -1); return c.astype(np.uint8)
def meter(a):
    """A camera's own meter: middle grey for the mean of the log, the lower middle of the frame counting more, bright sky less."""
    l = np.log2(np.maximum(a @ np.array([.2126, .7152, .0722]), 1e-5)); h, w = l.shape; y, x = np.mgrid[0:h, 0:w]; k = np.exp(-(((x / w - .5) / .45) ** 2 + ((y / h - .58) / .38) ** 2)); top = np.percentile(l, 90); k = k * np.where(l > top, .35, 1); return np.log2(.135) - float((l * k).sum() / k.sum())
def film(img, m, stops=0.0, adapt=0.0, lift=0.22, auto=0):
    lum = np.array([.2126, .7152, .0722]); sun, sky, s = m[:3], m[3:6], m[6]; card = (sun @ lum * max(s, 0.5) + sky @ lum * np.pi) / np.pi / 1.5; a = np.minimum(img[..., :3], 60 * card).astype(np.float64); stops += (0.9 * meter(a / card) - 0.45) if auto else 0; a = glare(a) / card * 2 ** (stops + 0.45); a = local(a, lift) if lift else a
    if adapt: t = sun * max(s, 0.5) + sky * np.pi; g = (t / (t @ lum)); a = a / g ** adapt
    y = (a @ lum)[..., None]; q = 1.03 * a * a / (a + 0.004); f = np.where(q < .30, q, .30 + .70 * (1 - np.exp(-(q - .30) / .70))); y2 = f @ lum; f = f + 0.0 * y; v = np.clip(f, 0, 1); v = np.where(v <= .0031308, 12.92 * v, 1.055 * v ** (1 / 2.4) - .055)
    d = np.random.default_rng(1).random(v.shape) - .5; return np.clip(v * 255 + d + .5, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    im, m = load(sys.argv[1]); a = [float(x) for x in sys.argv[3:]] + [0, 0, .22, 0, 0][len(sys.argv) - 3:]
    if a[3] == 2: Image.fromarray(heat(im, 2, 38)).save(sys.argv[2]); sys.exit()
    Image.fromarray(film(im, m, a[0], a[1], a[2], a[4])).save(sys.argv[2])
