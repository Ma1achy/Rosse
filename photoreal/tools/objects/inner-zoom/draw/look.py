"""Linear light to a picture: exposure from the mean, a film-like curve, grain or counting noise by instrument."""
import numpy as np
from PIL import Image
def load(f):
    b = open(f, 'rb').read(); w, h, c = np.frombuffer(b[:12], np.int32); return np.frombuffer(b[12:], np.float32).reshape(h, w, c).astype(np.float64)
def film(x, key=.17, white=None):
    """Exposure by the middle of the picture, then a curve with a soft shoulder; colour stays in the light."""
    l = x @ np.array([.2126, .7152, .0722]); e = key / np.exp(np.mean(np.log(l + .02 * l.mean() + 1e-12))) if white is None else 1 / white
    y = np.maximum(x * e, 0); y = y * (2.51 * y + .03) / (y * (2.43 * y + .59) + .14)
    y = np.clip(y, 0, 1); return np.where(y < .0031308, 12.92 * y, 1.055 * y ** (1 / 2.4) - .055)
def clean(x):
    """Lone bright specks of a path tracer: a pixel far over all its neighbours takes their middle."""
    p = np.pad(x, ((1, 1), (1, 1), (0, 0)), 'edge'); h, w = x.shape[:2]; n = np.stack([p[1 + a:1 + a + h, 1 + b:1 + b + w] for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]); l = n.sum(-1); s = np.sort(l, 0); c = x.sum(-1); lim = s[5] * 1.12 + 1e-9; k = np.maximum(c / lim, 1); med = np.median(n, 0); return np.where((k > 1)[..., None], med * (lim / (med.sum(-1) + 1e-9))[..., None], x)
def save(a, f): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f)
