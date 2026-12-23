"""python3 compare.py FULL.png CHEAP.png OUT.png   the default and the cheap setting side by side at full size (middle crop), and their difference raised 30 times"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
a, b = (Image.open(p).convert('RGB') for p in sys.argv[1:3]); w, h = a.size; x, y = np.asarray(a, float), np.asarray(b, float); box = (w // 4, h // 10, w // 4 + w // 2, h // 10 + h // 2)
d = np.clip(128 + 30 * (y - x), 0, 255).astype(np.uint8); f = ImageFont.load_default(24); o = Image.new('RGB', (w, h)); parts = [(a.crop(box), 'default'), (b.crop(box), 'cheap'), (a.resize((w // 2, h // 2)), 'default, whole'), (Image.fromarray(d).resize((w // 2, h // 2)), 'difference raised 30 times (grey: none)')]
for k, (i, l) in enumerate(parts): p = (k % 2 * (w // 2), k // 2 * (h // 2)); o.paste(i, p); q = ImageDraw.Draw(o); q.rectangle((*p, p[0] + 14 + q.textlength(l, f), p[1] + 34), fill=(0, 0, 0)); q.text((p[0] + 7, p[1] + 4), l, (240, 240, 240), f)
o.save(sys.argv[3]); e = np.abs(y - x).mean(axis=2); s = lambda v: np.asarray(Image.fromarray(v.astype(np.uint8)).resize((w // 16, h // 16), Image.BOX), float); print(f'mean difference {e.mean():.2f} of 255, after a blur of 16 pixels {np.abs(s(y) - s(x)).mean():.2f}')
