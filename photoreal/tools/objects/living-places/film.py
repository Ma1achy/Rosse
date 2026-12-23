"""Film step for places: python3 film.py in.raw out.png stops night band lift. The shared curve, glare and meter of ../living-ground/develop.py; at night the eye's own loss of colour and of light."""
import sys, os, numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'living-ground'))
import develop as D
def night(rgb, k):
    """Moonlight as eyes report it: little colour, a cool cast, darker. A camera look, not physics (Purkinje shift; strength OURS)."""
    a = rgb.astype(np.float64) / 255; y = a @ np.array([.12, .60, .28]); g = np.stack([y * .74, y * .92, y * 1.16], -1); lamp = (np.clip((a[..., 1] - a[..., 2] - .38) / .2, 0, 1) * np.clip((a[..., 1] - .55) / .2, 0, 1))[..., None]; k = k * (1 - lamp); return np.clip(255 * (a * (1 - .72 * k) + g * .72 * k), 0, 255).astype(np.uint8)
if __name__ == '__main__':
    im, m = D.load(sys.argv[1]); stops, dark, band, lift = [float(x) for x in sys.argv[3:7]]
    if band == 2: Image.fromarray(D.heat(im, 2, 38)).save(sys.argv[2]); sys.exit()
    o = D.film(im, m, stops - 1.7 * dark, 0, lift, 1); Image.fromarray(night(o, dark) if dark else o).save(sys.argv[2])
