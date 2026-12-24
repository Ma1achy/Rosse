"""prints.py IN.f32 OUT.png [key=value ...]: the shared developing step (cinematic-light), with the tracer's own exposure rule: ev = stops over sunlit white. scale = width of the PNG. label=0 leaves the words off."""
import os, sys, numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here + '/../shared/cinematic-light')
import develop as D
from PIL import Image, ImageDraw, ImageFont
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n): return ImageFont.truetype(FONT, n) if os.path.exists(FONT) else ImageFont.load_default(n)
def read(p): b = open(p, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); return np.frombuffer(b[8:], '<f4').reshape(h, w, 3).astype(float)
def show(a, keys):
    k = dict(x.split('=') for x in keys); ev = k.pop('ev', '0'); w = int(k.pop('scale', 0)); label = k.pop('label', 'offline drawing'); f = D.options([f'{a}={b}' for a, b in k.items()]); f.setdefault('white', 'space'); f.setdefault('grain', .006); f.setdefault('glare', .010); f['gain'] = .18 / (133 / np.pi * .8) * 2 ** (1.2 + float(ev))
    im = D.develop(a, D.Film(**f)); s = D.spread(im); im = Image.fromarray(im)
    if w: im = im.resize((w, im.height * w // im.width), Image.LANCZOS)
    if label != '0': n = max(12, im.width // 110); d = ImageDraw.Draw(im); t = label; x = im.width - d.textlength(t, font(n)) - n; d.text((x + 1, im.height - 2 * n + 1), t, fill=(0, 0, 0), font=font(n)); d.text((x, im.height - 2 * n), t, fill=(200, 200, 195), font=font(n))
    return im, s
if __name__ == '__main__': im, s = show(read(sys.argv[1]), sys.argv[3:]); im.save(sys.argv[2]); print(os.path.basename(sys.argv[2]), {a: round(b, 3) for a, b in s.items()})
