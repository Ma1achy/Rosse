"""cut.py CUT.txt OUT.png x0 x1: waves in section at eight moments, true scale, with the bed; from `coast NAME --cut Y`."""
import sys, numpy as np
from PIL import Image, ImageDraw
a = np.array([[float(v) for v in l.split()[1:]] for l in open(sys.argv[1]) if l.startswith('cut')]); x0, x1 = float(sys.argv[3]), float(sys.argv[4]); k = 1500 / (x1 - x0); n = int(a[:, 0].max()) + 1; H = int(max(6.5 * k, 60)) if k > 12 else 130; H = min(H, 230); im = Image.new('RGB', (1500, H * n), (240, 240, 235)); d = ImageDraw.Draw(im)
for i in range(n):
    b = a[a[:, 0] == i]; y = lambda z: H * (i + .62) - z * k
    d.line([(k * (x - x0), y(z)) for x, z in b[:, [1, 4]]], fill=(150, 120, 80)); m = b[b[:, 3] > b[:, 4]]; p = [(k * (x - x0), y(z)) for x, z in m[:, [2, 3]]]
    for q in range(len(p) - 1):
        if abs(p[q][0] - p[q + 1][0]) < 60: d.line([p[q], p[q + 1]], fill=(255, 60, 60) if m[q, 5] > .5 else (20, 70, 140), width=2)
im.save(sys.argv[2])
