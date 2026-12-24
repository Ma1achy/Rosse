"""Silhouettes: five greys by distance, nothing else. python3 shape.py in.raw out.png"""
import sys, numpy as np
from PIL import Image
b = open(sys.argv[1], 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); d = np.frombuffer(b[44:], '<f4').reshape(h, w, 4)[..., 3]; land = d < 9e5; q = np.log(np.maximum(d, 1)); g = np.full(d.shape, 242.)
if land.any(): e = np.quantile(q[land], [0, .3, .55, .75, .9, 1]); g[land] = np.array([22, 62, 105, 150, 192])[np.clip(np.searchsorted(e, q[land], 'right') - 1, 0, 4)]
Image.fromarray(g.astype('u1')).convert('RGB').save(sys.argv[2])
