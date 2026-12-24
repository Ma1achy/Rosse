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
def save(a, f): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f)
