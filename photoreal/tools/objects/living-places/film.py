"""Film step for places: python3 film.py in.raw out.png stops night band lift. The shared curve, glare and meter of ../living-ground/develop.py; at night the eye's own loss of colour and of light."""
import sys, os, numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'living-ground'))
import develop as D
def night(rgb, k):
    """Moonlight as eyes report it: little colour, a cool cast, darker. A camera look, not physics (Purkinje shift; strength OURS)."""
    a = rgb.astype(np.float64) / 255; y = a @ np.array([.12, .60, .28]); g = np.stack([y * .74, y * .92, y * 1.16], -1); lamp = (np.clip((a[..., 1] - a[..., 2] - .38) / .2, 0, 1) * np.clip((a[..., 1] - .55) / .2, 0, 1))[..., None]; k = k * (1 - lamp); return np.clip(255 * (a * (1 - .72 * k) + g * .72 * k), 0, 255).astype(np.uint8)
def lone(im, far=3.0):
    """One pixel (or two) far brighter than all round it is the luck of a few paths, not light: it is brought down to its third brightest neighbour. Taken away, not spread, so a little light is lost. Off at night, where lamps and stars are such pixels."""
    y = im[..., :3] @ np.array([.21, .72, .07], im.dtype); p = np.pad(y, 1, mode='edge'); h, w = y.shape
    third = np.sort(np.stack([p[1 + j:1 + j + h, 1 + i:1 + i + w] for j in (-1, 0, 1) for i in (-1, 0, 1) if i or j]), 0)[5]
    out = im.copy(); out[..., :3] *= np.where(y > far * third + 1e-6, third / np.maximum(y, 1e-9), 1)[..., None].astype(im.dtype); return out
if __name__ == '__main__':
    im, m = D.load(sys.argv[1]); stops, dark, band, lift = [float(x) for x in sys.argv[3:7]]
    if band == 2: Image.fromarray(D.heat(im, 2, 38)).save(sys.argv[2]); sys.exit()
    if not dark and not band: im = lone(im)
    o = D.film(im, m, stops - 1.7 * dark, 0, lift, 1); Image.fromarray(night(o, dark) if dark else o).save(sys.argv[2])
