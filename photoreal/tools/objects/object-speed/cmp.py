import sys, numpy as np
from PIL import Image
def f(x, k): x = np.clip(x * k, 0, None); x = 1 - np.exp(-x); return (255 * np.clip(x, 0, 1)**(1/2.2)).astype(np.uint8)
def side(a, b, path, box, k, diff=None):
    y0, y1, x0, x1 = box; A, B = a[y0:y1, x0:x1], b[y0:y1, x0:x1]; r = [f(A, k), f(B, k)]
    if diff: r.append(np.clip(128 + 128 * diff * (B - A) * k, 0, 255).astype(np.uint8))
    Image.fromarray(np.concatenate(r, 0 if (x1 - x0) > (y1 - y0) else 1)).save(path)
