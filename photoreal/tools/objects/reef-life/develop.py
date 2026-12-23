"""Film for pictures taken under water: python3 develop.py in.raw out.png [stops] [white 0..1] [lift] [punch]. Uses the film of ../living-ground/develop.py.
A camera under water meters the scene and sets its white part of the way to the light down there; `white` is that part. Nothing here is physics."""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'living-ground'))
import develop as D
from PIL import Image
L = np.array([.2126, .7152, .0722])
def film(im, m, stops=0.0, white=0.6, lift=0.15, punch=1.0, held=None):
    """held: a file that keeps the first frame's exposure for a whole clip."""
    a = np.maximum(im[..., :3], 0).astype(np.float64); sun, sky, s = m[:3], m[3:6], m[6]; card = np.maximum(sun * max(s, .3) / np.pi + sky, 1e-9)
    if card.max() > 1e-6: g = card / (card @ L); a = a / np.maximum(g, 0.06) ** white
    e = 0.88 * D.meter(a)
    if held:
        if os.path.exists(held): e = float(open(held).read())
        else: open(held, 'w').write(str(e))
    a = a * 2 ** (e + stops + 0.35 + 0.12 * 0); a = np.minimum(a, 60); a = D.glare(a); a = D.local(a, lift) if lift else a
    y = (a @ L)[..., None]; a = np.maximum(y + (a - y) * (0.92 + 0.16 * punch), 0); q = 1.05 * a ** 1.12 * a / (a + 0.006); top = q.max(-1, keepdims=True); f = lambda q: np.where(q < .32, q, .32 + .68 * (1 - np.exp(-(q - .32) / .68)))
    h = q * f(top) / np.maximum(top, 1e-9); v = 0.45 * h + 0.55 * f(q); v = np.clip(v, 0, 1); v = np.where(v <= .0031308, 12.92 * v, 1.055 * v ** (1 / 2.4) - .055); d = np.random.default_rng(1).random(v.shape) - .5; return np.clip(v * 255 + d + .5, 0, 255).astype(np.uint8)
if __name__ == '__main__': im, m = D.load(sys.argv[1]); Image.fromarray(film(im, m, *[float(x) for x in sys.argv[3:7]], *sys.argv[7:8])).save(sys.argv[2])
