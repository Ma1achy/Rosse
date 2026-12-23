"""Linear light to pictures as a camera would take them: exposure, glare from the true brightness, film curve. No survey stretch.

    python3 develop.py IN.sky.f32 W H OUT.png [exposure]
"""
import sys
import numpy as np
from PIL import Image
from scipy.fft import irfft2, next_fast_len, rfft2
from scipy.ndimage import gaussian_filter

LUMA = np.array([.2126, .7152, .0722])
# the three bands are close to a display's own; a little of each neighbour is taken out, as a camera's colour matrix does
MATRIX = np.array([[1.22, -.19, -.03], [-.10, 1.19, -.09], [0, -.14, 1.14]])

_K = {}
def _kernel(h, w, H, W, fov):
    """Transform of the light a lens throws wide: r^-2.6 outside a small core, sum one over the sky, never cut to a square."""
    k = (h, w, H, W)
    if k not in _K:
        y, x = np.fft.fftfreq(H) * H, np.fft.fftfreq(W) * W; r2 = (x[None] ** 2 + y[:, None] ** 2) / (w * .0011) ** 2
        g = (1 + r2) ** -1.3; _K[k] = np.fft.rfft2(g / g.sum())
    return _K[k]
def glare(a, share=.07):
    h, w = a.shape[:2]; H, W = next_fast_len(2 * h, True), next_fast_len(2 * w, True); K = _kernel(h, w, H, W, 0)
    return (1 - share) * a + share * np.maximum(np.stack([irfft2(rfft2(a[..., c], (H, W)) * K, (H, W))[:h, :w] for c in range(3)], -1), 0)
def film(x):
    """Each layer saturates alone and leaks a little into the others, so bright light rolls off towards white."""
    x = np.maximum(x, 0) @ (np.eye(3) * .925 + .025)
    y = 1 - np.exp(-1.18 * x ** 1.08)
    return np.where(y < .0031308, 12.92 * y, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - .055)
def develop(rgb, exposure, share=.07, grain=.0015, seed=1):
    x = rgb.astype('f8') * exposure
    x = glare(x, share) @ MATRIX.T
    if grain: x = x + np.random.default_rng(seed).normal(0, 1, x.shape) * np.sqrt(grain ** 2 + 2e-5 * np.maximum(x, 0))
    return np.uint8(np.clip(film(x), 0, 1) * 255 + .5)
def level(rgb, pct=99.0): return .8 / max(np.percentile(rgb @ LUMA, pct), 1e-300)

if __name__ == '__main__':
    f, w, h, o = sys.argv[1:5]; a = np.fromfile(f, 'f4').reshape(int(h), int(w), -1)[..., :3]
    e = float(sys.argv[5]) if len(sys.argv) > 5 else level(gaussian_filter(a, (2, 2, 0))); print('exposure', e)
    Image.fromarray(develop(a, e)).save(o)
