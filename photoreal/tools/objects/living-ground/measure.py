"""How alike the levels are: python3 measure.py OUT oak spruce birch. Cover against the sky, and light of the crown, each over level 0."""
import sys, numpy as np
from develop import load
lum = np.array([.2126, .7152, .0722])
for n in sys.argv[2:]:
    base = None
    for l in range(6):
        a, m = load(f'{sys.argv[1]}/level-{n}-{l}.raw'); h, w, _ = a.shape; y1 = int(h * 0.60); y0 = int(h * .04); sky = np.clip(a[y0:y1, :, 3] / 1e6, 0, 1); c = 1 - sky; edge = a[y0:y1, :12, :3].mean(1, keepdims=True); tree = (a[y0:y1, :, :3] - edge * sky[..., None]); L = tree.sum((0, 1)) / c.sum(); v = np.array([c.sum(), *L]); base = v if base is None else base
        print(f'{n:7s} level {l}: cover {v[0] / base[0]:.3f}  red {v[1] / base[1]:.3f} green {v[2] / base[2]:.3f} blue {v[3] / base[3]:.3f}')
