"""Film. python3 develop.py in.raw out.png [ev=STOPS|auto=1] [heat=LO,HI] [glare=.03]. Linear light at three wavelengths to a picture: glare of a lens, one exposure, a soft shoulder that keeps the hue."""
import sys, numpy as np
from PIL import Image, ImageDraw
LUM = np.array([.2126, .7152, .0722])
def load(p):
    b = open(p, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); return np.frombuffer(b[8:], '<f4').reshape(h, w, 3).astype(np.float64)
def glare(a, share):
    if share <= 0: return a
    h, w, _ = a.shape; H, W = 2 * h, 2 * w; y = np.fft.fftfreq(H)[:, None] * H; x = np.fft.fftfreq(W)[None] * W; r2 = x * x + y * y; s = w / 1600
    k = 1 / (r2 + (1.6 * s) ** 2) ** 1.3; k = share * k / k.sum() + (1 - share) * (r2 == 0); F = np.fft.rfft2(k); o = np.empty_like(a)
    for c in range(3): o[..., c] = np.fft.irfft2(np.fft.rfft2(np.pad(a[..., c], ((0, H - h), (0, W - w)), mode='symmetric')) * F, s=(H, W))[:h, :w]
    return np.maximum(o, 0)
def meter(a):
    l = np.log2(np.maximum(a @ LUM, 1e-12)); h, w = l.shape; y, x = np.mgrid[0:h, 0:w]; k = np.exp(-(((x / w - .5) / .45) ** 2 + ((y / h - .55) / .4) ** 2)); k = k * np.where(l > np.percentile(l, 92), .4, 1); return np.log2(.13) - float((l * k).sum() / k.sum())
def film(a, ev, share=.03):
    a = glare(a, share) * 2 ** ev; l = np.maximum(a @ LUM, 1e-12)[..., None]; a = a * (l / .16) ** .10;  # a print's slope: a little steeper than the scene
    y = np.maximum(a @ LUM, 1e-12)[..., None]; m = a.max(-1, keepdims=True); q = m * m / (m + .004) * 1.03; f = np.where(q < .35, q, .35 + .65 * (1 - np.exp(-np.maximum(q - .35, 0) / .65))); v = a * f / np.maximum(m, 1e-12)
    over = np.clip((np.log2(np.maximum(m, 1e-9)) - .6) / 5.0, 0, 1) ** 1.3 * .75; v = v * (1 - over) + f * over  # very bright light clears the film in all three layers
    v = np.clip(v, 0, 1); v = np.where(v <= .0031308, 12.92 * v, 1.055 * v ** (1 / 2.4) - .055); d = np.random.default_rng(1).random(v.shape) - .5; return np.clip(v * 255 + d + .5, 0, 255).astype(np.uint8)
def kelvin(a, um=10.5):
    return 14387.77 / um / np.log(1 + 1.191043e8 / um ** 5 / np.maximum(a[..., 1], 1e-12))
def heat(a, lo, hi):
    """Heat picture: brightness temperature at 10.5 um from black, cold, to white, hot. The colours are a palette, not light."""
    t = np.clip((kelvin(a) - lo) / (hi - lo), 0, 1); c = np.stack([np.interp(t, [0, .25, .5, .75, 1], k) for k in ([4, 60, 176, 240, 255], [4, 24, 48, 140, 250], [16, 110, 96, 30, 210])], -1); im = Image.fromarray(c.astype(np.uint8)); w, h = im.size; d = ImageDraw.Draw(im); s = max(1, w // 800); n = 200 * s
    for i in range(n): u = i / n; d.line([(12 * s + i, h - 14 * s), (12 * s + i, h - 8 * s)], fill=tuple(int(np.interp(u, [0, .25, .5, .75, 1], k)) for k in ([4, 60, 176, 240, 255], [4, 24, 48, 140, 250], [16, 110, 96, 30, 210])))
    d.text((12 * s, h - 28 * s), f'{lo:.0f} K', fill=(255, 255, 255), font_size=10 * s); d.text((n - 10 * s, h - 28 * s), f'{hi:.0f} K', fill=(255, 255, 255), font_size=10 * s); return im
if __name__ == '__main__':
    o = dict(x.split('=', 1) for x in sys.argv[3:]); a = load(sys.argv[1])
    if o.get('heat'): lo, hi = map(float, o['heat'].split(',')); heat(a, lo, hi).save(sys.argv[2])
    else: ev = float(o.get('ev', 0)) + (meter(a) if o.get('auto', '1') == '1' else 0); Image.fromarray(film(a, ev, float(o.get('glare', .03)))).save(sys.argv[2]); print(f'ev {ev:.2f}')
