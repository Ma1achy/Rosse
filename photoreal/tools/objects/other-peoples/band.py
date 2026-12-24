"""Colour for the bands that eyes do not have: python3 band.py heat|sound in.raw out.png [lo hi] ["words"]. The colours are a key, not light; the scale is drawn on the picture."""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
mode, src, dst = sys.argv[1:4]; b = open(src, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); a = np.frombuffer(b[44:], '<f4').reshape(h, w, 4).astype(float); F = ImageFont.load_default; words = sys.argv[6] if len(sys.argv) > 6 else ''
KEY = np.array([[6, 5, 22], [48, 14, 84], [122, 30, 98], [196, 56, 66], [236, 116, 34], [250, 190, 66], [255, 250, 214]], float)
def ramp(t, K=KEY): t = np.clip(t, 0, 1) * (len(K) - 1); i = np.minimum(t.astype(int), len(K) - 2); f = (t - i)[..., None]; return K[i] * (1 - f) + K[i + 1] * f
if mode == 'heat':
    c = 14387.8 / 10; e = np.maximum(a[..., 0], 1e-6); T = c / np.log(1 + (math.exp(c / 300) - 1) / e) - 273.15; seen = a[..., 3] < 1e5; seen &= e > 1e-3; lo, hi = float(sys.argv[4]), float(sys.argv[5]); o = ramp((T - lo) / (hi - lo)); o[~seen] = (3, 3, 10); label = lambda v: f'{v:.0f} C'
else:
    d = a[..., 3]; t = 2 * d / 330.; lo, hi = 0., float(sys.argv[5]); s = a[..., 0] * np.maximum(d, 1.); g = s / np.percentile(s[s > 0], 97); g = np.clip(g, 0, 1) ** .6; K = np.array([[255, 236, 200], [240, 170, 90], [200, 90, 90], [120, 80, 160], [60, 100, 170], [40, 130, 130]], float); o = ramp((t - lo) / (hi - lo), K) * g[..., None]; o[d > 1e5] = 2; label = lambda v: f'{v:.2f} s'
im = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)); D = ImageDraw.Draw(im); s = w / 1600; x0, y0, L = int(40 * s), int(h - 60 * s), int(420 * s)
for i in range(L): D.line([(x0 + i, y0), (x0 + i, y0 + int(18 * s))], fill=tuple(int(v) for v in ramp(np.array([i / L]), KEY if mode == 'heat' else K)[0]))
for i in range(5): D.text((x0 + i * L / 4 - 14 * s, y0 + 22 * s), label(lo + (hi - lo) * i / 4), font=F(int(20 * s)), fill=(230, 230, 230))
D.text((x0, y0 - 34 * s), words, font=F(int(24 * s)), fill=(230, 230, 230)); im.save(dst); print(dst, 'done')
