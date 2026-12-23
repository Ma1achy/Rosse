"""Takes the sampler's grain out of a picture before the film step: python3 still.py in.raw. Non-local means steered by each pixel's own measured error
(after Rousselle and others 2012, recalled): two places are averaged only where they differ by less than their noise explains, so detail above the noise stays."""
import sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
def box(a, r):
    for ax in (0, 1):
        n = a.shape[ax]; c = np.cumsum(np.concatenate([np.zeros_like(np.take(a, [0], ax)), np.take(a, np.clip(np.arange(-r, n + r), 0, n - 1), ax)], ax), ax, dtype=np.float64); a = (np.take(c, np.arange(2 * r + 1, n + 2 * r + 1), ax) - np.take(c, np.arange(n), ax)).astype(np.float32) / (2 * r + 1)
    return a
def still(im, reach=6, k=0.55):
    c = im[..., :3]; l = c @ np.array([.2126, .7152, .0722], np.float32); v = box(im[..., 3] ** 2, 1); h, w = l.shape; todo = [(y, x) for y in range(-reach, reach + 1) for x in range(-reach, reach + 1)]
    def part(ts):
        o = np.zeros_like(c); s = np.zeros((h, w), np.float32)
        for y, x in ts:
            yy = np.clip(np.arange(h) + y, 0, h - 1); xx = np.clip(np.arange(w) + x, 0, w - 1); q = l[yy][:, xx]; vq = v[yy][:, xx]; d = ((l - q) ** 2 - (v + np.minimum(v, vq))) / (1e-10 + k * k * (v + vq)); g = np.exp(-np.maximum(box(d, 1), 0)); o += g[..., None] * c[yy][:, xx]; s += g
        return o, s
    with ThreadPoolExecutor(4) as p: r = list(p.map(part, [todo[i::4] for i in range(4)]))
    out = im.copy(); out[..., :3] = sum(a for a, _ in r) / sum(b for _, b in r)[..., None]; return out
if __name__ == '__main__':
    b = open(sys.argv[1], 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); im = np.frombuffer(b[44:], '<f4').reshape(h, w, 4); o = still(im); open(sys.argv[1], 'wb').write(b[:44] + o.astype('<f4').tobytes())
