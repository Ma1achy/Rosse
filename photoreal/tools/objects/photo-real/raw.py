#!/usr/bin/env python3
"""The raw light beside the finished picture: raw.py in.f32 out.png x0 y0 x1 y1 [stops]. Left: linear light times one number, clipped, no glare, no curve, no noise. Right: developed. Nothing is smoothed in either."""
import sys
import numpy as np
from PIL import Image
from camera import load, develop, srgb
x = load(sys.argv[1]); L = load.light; y = develop(x, float(sys.argv[7]) if len(sys.argv) > 7 else 0., light=L); g = develop.gain
h, w = x.shape[:2]; a, b, c, d = [float(v) for v in sys.argv[3:7]]; s = (slice(int(b * h), int(d * h)), slice(int(a * w), int(c * w)))
f = lambda z: (np.clip(srgb(np.clip(z, 0, 1)), 0, 1) * 255 + .5).astype(np.uint8)
l, r = f(x[s] * g), f(y[s]); Image.fromarray(np.concatenate([l, np.full((l.shape[0], 12, 3), 255, np.uint8), r], 1)).save(sys.argv[2])
