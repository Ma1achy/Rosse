"""Camera and film for the linear pictures: white balance to the star, glare in the lens, exposure, a curve that rolls off to white.   python3 develop.py IN.f32 OUT.png [ev] [band: eye|nir|heat]"""
import os, sys
import numpy as np
from PIL import Image
SAT, CON = float(os.environ.get('SAT', 1.14)), float(os.environ.get('CON', .38))
def load(p): a = np.fromfile(p, '<f4'); w, h = int(a[0]), int(a[1]); return a[2:].reshape(h, w, 5)
def film(x): a, b, c, d, e = 2.51, .03, 2.43, .59, .14; x = x * .62; return np.clip(x * (a * x + b) / (x * (c * x + d) + e), 0, 1)
def glare(x):
    from scipy.ndimage import gaussian_filter as g
    s = x.shape[1] / 1600; o = x * .955
    for r, k in ((2.2, .022), (9, .012), (45, .007), (190, .004)): o = o + k * np.stack([g(x[..., i], r * s) for i in range(x.shape[-1])], -1)
    return o
def code(x): x = np.clip(x, 0, 1); return np.where(x < .0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - .055)
def star(t):
    'What an eye used to this star calls white, most of the way (0.8): Planck light at the three wavelengths.'
    l = np.array([610., 550., 465.]); b = 1 / (l ** 5 * (np.exp(1.4388e7 / (l * t)) - 1)); return (b / b[1]) ** .8
def develop(p, ev=0., band='eye', white=None):
    a = load(p); white = star(white) if np.isscalar(white) and white else white
    if band == 'heat': t = np.clip((a[..., 4] - 200) / 115, 0, 1); return (code(np.stack([t ** 1.3] * 3, -1)) * 255 + .5).astype('u1')
    x = np.stack([a[..., 3] * .75, a[..., 0], a[..., 1]], -1) if band == 'nir' else a[..., :3]
    if white is not None and band == 'eye': x = x / np.asarray(white)
    x = film(glare(x) * 2 ** ev * 1.9); g = x @ [.2126, .7152, .0722]; x = g[..., None] + (x - g[..., None]) * SAT; x = np.clip(x, 0, 1); x = x * (1 + CON * (x - .32) * (1 - x))
    n = np.random.default_rng(1).normal(0, .0035, x.shape[:2])[..., None]; return (code(np.clip(x + n * np.sqrt(np.clip(x, 0, 1) + .02), 0, 1)) * 255 + .5).astype('u1')
if __name__ == '__main__': Image.fromarray(develop(sys.argv[1], float(sys.argv[3]) if len(sys.argv) > 3 else 0, sys.argv[4] if len(sys.argv) > 4 else 'eye', float(sys.argv[5]) if len(sys.argv) > 5 else 5772.)).save(sys.argv[2])
