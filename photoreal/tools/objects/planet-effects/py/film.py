"""The camera: python3 film.py in.raw out.png [stops=0] [meter=0.8] [key=0.16] [warm=0] [crop...]. The film curve, glare and grain filter are ../ground-close/develop.py's; what is added is a meter that reads the picture itself, as a camera does:
`meter` is how far it follows the picture (1) from the open-sky setting (0)."""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ground-close'))
import develop as D
from PIL import Image
Y = np.array([.2126, .7152, .0722])
def meter(im, m, follow=.8, key=.16):
    """Stops against the open-sky setting: middle-weighted mean of log light, bright sky counted less."""
    sun, sky, s = m[:3], m[3:6], m[6]; card = (sun @ Y * max(s, .5) + sky @ Y * np.pi) / np.pi / 1.5; l = np.maximum(im[..., :3] @ Y, 1e-9) / card; h, w = l.shape; y, x = np.mgrid[0:h, 0:w]; g = np.exp(-(((x / w - .5) / .42) ** 2 + ((y / h - .55) / .42) ** 2)); t = np.quantile(l, .97); g = g * (l < t); a = np.exp((np.log(l + 1e-7) * g).sum() / g.sum()); return follow * np.log2(key / a)
def develop(p, stops=0., follow=.8, key=.16, warm=0., fixed=None):
    im, m = D.load(p); e = meter(im, m, follow, key) if fixed is None else fixed; big = e + stops; k = 2. ** big; im = im.copy(); im[..., :3] *= k; m = m.copy(); return D.film(im, m, 0., warm), e
if __name__ == '__main__':
    kw = {k: float(v) for k, v in (a.split('=') for a in sys.argv[3:])}; v, e = develop(sys.argv[1], kw.get('stops', 0.), kw.get('meter', .8), kw.get('key', .16), kw.get('warm', 0.), kw.get('fixed')); Image.fromarray(v).save(sys.argv[2]); print(f'{sys.argv[2]}: {e:+.2f} stops from the open sky')
