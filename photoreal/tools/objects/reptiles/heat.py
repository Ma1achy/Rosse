"""Heat picture: light at 10 um back to the temperature a camera would read, on a labelled scale. The colours are a chosen display, the numbers are the scene's own. heat.py IN.raw OUT.png [LOW HIGH]"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
b = open(sys.argv[1], 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); a = np.frombuffer(b[44:], '<f4').reshape(h, w, 4)[..., 0].astype(float)
L = 10e-6; t = .01438777 / L / np.log(1.191043e-16 / L ** 5 * 1e-6 / np.maximum(a, 1e-6) + 1) - 273.15; lo, hi = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else np.percentile(t, [2, 99.7])
stops = np.array([[8, 8, 30], [60, 20, 110], [150, 35, 105], [220, 80, 50], [250, 165, 40], [255, 250, 215]], float); x = np.clip((t - lo) / (hi - lo), 0, 1) * 5; i = np.minimum(x.astype(int), 4); f = (x - i)[..., None]; o = Image.fromarray((stops[i] * (1 - f) + stops[i + 1] * f).astype('u1')); d = ImageDraw.Draw(o); q = ImageFont.load_default(int(h / 45)); n = int(h * .5); X = int(w * .955)
for k in range(n): v = 5 * (1 - k / n); j = min(int(v), 4); c = stops[j] * (1 - v + j) + stops[j + 1] * (v - j); d.line((X, h // 4 + k, X + w // 80, h // 4 + k), fill=tuple(int(z) for z in c))
for s in range(6): v = lo + (hi - lo) * s / 5; d.text((X - w * .035, h * .75 - n * s / 5 - h / 90), f'{v:.0f} C', fill='white', font=q)
d.text((w * .02, h * .02), 'Thermal infrared, 10 um. Colours are a scale for the eye', fill='white', font=q); o.save(sys.argv[2]); print('5, 50, 95 %:', np.percentile(t, [5, 50, 95]).round(1))
