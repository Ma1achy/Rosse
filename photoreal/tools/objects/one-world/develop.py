"""Linear light to pictures as a camera would take them: exposure, glare from the true brightness, film curve. No survey stretch.

    python3 develop.py IN.sky.f32 W H OUT.png [exposure]
"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

LUMA = np.array([.2126, .7152, .0722])
# the three bands are close to a display's own; a little of each neighbour is taken out, as a camera's colour matrix does
MATRIX = np.array([[1.22, -.19, -.03], [-.10, 1.19, -.09], [0, -.14, 1.14]])

def glare(a, share=.16):
    """Light the lens and eye throw wide: a sum of Gaussians close to the r^-2 to r^-3 wings measured in cameras (OURS)."""
    h, w = a.shape[:2]; out = (1 - share) * a; left = share
    for s, part in ((.0016, .46), (.0055, .27), (.02, .17), (.07, .10)):
        k = max(1, int(s * w / 3)); b = a
        if k > 1:
            H, W = -(-h // k) * k, -(-w // k) * k
            b = np.pad(a, ((0, H - h), (0, W - w), (0, 0)), mode='edge').reshape(H // k, k, W // k, k, 3).mean((1, 3))
        g = np.stack([gaussian_filter(b[..., c], s * w / k, mode='nearest', truncate=3) for c in range(3)], -1)
        if k > 1: g = np.stack([np.asarray(Image.fromarray(g[..., c].astype('f4')).resize((W, H), Image.BICUBIC)) for c in range(3)], -1)[:h, :w]
        out = out + left * part * g
    return out
def film(x):
    """Each layer saturates alone and leaks a little into the others, so bright light rolls off towards white."""
    x = np.maximum(x, 0) @ (np.eye(3) * .925 + .025)
    y = 1 - np.exp(-1.18 * x ** 1.08)
    return np.where(y < .0031308, 12.92 * y, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - .055)
def develop(rgb, exposure, share=.16, grain=.0015, seed=1):
    x = rgb.astype('f8') * exposure
    x = glare(x, share) @ MATRIX.T
    if grain: x = x + np.random.default_rng(seed).normal(0, 1, x.shape) * np.sqrt(grain ** 2 + 2e-5 * np.maximum(x, 0))
    return np.uint8(np.clip(film(x), 0, 1) * 255 + .5)
def level(rgb, pct=99.0): return .8 / max(np.percentile(rgb @ LUMA, pct), 1e-300)

if __name__ == '__main__':
    f, w, h, o = sys.argv[1:5]; a = np.fromfile(f, 'f4').reshape(int(h), int(w), -1)[..., :3]
    e = float(sys.argv[5]) if len(sys.argv) > 5 else level(gaussian_filter(a, (2, 2, 0))); print('exposure', e)
    Image.fromarray(develop(a, e)).save(o)
