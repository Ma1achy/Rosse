"""The camera: python3 film.py in.raw out.png [stops=0] [meter=0.8] [key=0.16] [warm=0] [fixed=STOPS]
The film curve, glare and grain filter are ../ground-close/develop.py's. Added here: a meter that reads the picture itself, as a camera does (`meter`: how far it follows the picture, 1, from the open-sky setting, 0),
and night: a dark place is left dark, and colour fades as it does for an eye."""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ground-close'))
import develop as D
from PIL import Image
Y = np.array([.2126, .7152, .0722])
CD = 1.33e5 / 19.6   # one unit of light in cd/m2
DIM = .45            # stops left dark for each tenfold below 3 cd/m2 (OURS)
def meter(im, m, follow=.8, key=.16):
    """Stops against the open-sky setting, and the place's own brightness in cd/m2: middle-weighted mean of log light, the brightest 3 % left out."""
    sun, sky, s = m[:3], m[3:6], m[6]
    card = (sun @ Y * max(s, .5) + sky @ Y * np.pi) / np.pi / 1.5
    l = np.maximum(im[..., :3] @ Y, 1e-9 * card) / card; h, w = l.shape
    y, x = np.mgrid[0:h, 0:w]; g = np.exp(-(((x / w - .5) / .42)**2 + ((y / h - .55) / .42)**2)); g = g * (l < np.quantile(l, .97))
    a = np.exp((np.log(l + 1e-7) * g).sum() / g.sum()); lum = a * card * CD
    dark = max(0., np.log10(3. / max(lum, 1e-7)))
    return follow * np.log2(key / a) - DIM * dark, lum
def bloom(a, m):
    """The shared film step cuts light at 60 cards before its glare; what lies above, a spark or a firefly, keeps its glare here, in its own colour: 4 % of it in a soft core and wide wings."""
    sun, sky, s = m[:3], m[3:6], m[6]; card = (sun @ Y * max(s, .5) + sky @ Y * np.pi) / np.pi / 1.5; x = np.clip(a - 60 * card, 0, 3e5 * card)
    if x.max() <= 0 or (x.sum(-1) > 0).mean() > .02: return a   # a sun or a bright sky has its own glare already
    h, w, _ = a.shape; f = w / 1600; yy = np.fft.fftfreq(2 * h)[:, None] * 2 * h; xx = np.fft.fftfreq(2 * w)[None] * 2 * w; r2 = xx * xx + yy * yy; k = .6 * np.exp(-r2 / (2 * (2.2 * f)**2)); k /= k.sum() / .6; q = 1 / (r2 + (3 * f)**2)**1.4; k += .4 * q / q.sum(); K = np.fft.rfft2(k)
    return a + .04 * np.stack([np.maximum(np.fft.irfft2(np.fft.rfft2(x[..., c], s=(2 * h, 2 * w)) * K, s=(2 * h, 2 * w))[:h, :w], 0) for c in range(3)], -1)
def develop(p, stops=0., follow=.8, key=.16, warm=0., fixed=None):
    im, m = D.load(p); im = im.copy(); e, lum = meter(im, m, follow, key)
    if fixed is not None: e = fixed
    c = im[..., :3]; own = np.maximum(c @ Y, 0) * CD; see = np.log10(np.maximum(np.maximum(own, .6 * lum), 1e-7))   # an eye's cones work wherever it is bright enough, a spark in the dark included
    cone = np.clip((see + 3.2) / 3.4, .45, 1.)[..., None]   # colour fades below about 1 cd/m2 (after CIE 191, simplified; a camera keeps more, so never below .45)
    if cone.min() < 1: rod = (c @ np.array([.03, .45, .52]))[..., None] * np.array([.88, .99, 1.18]); im[..., :3] = cone * c + (1 - cone) * rod
    im[..., :3] *= 2.**(e + stops); im[..., :3] = bloom(im[..., :3], m); return D.film(im, m, 0., warm), e, lum
if __name__ == '__main__':
    kw = {k: float(v) for k, v in (a.split('=') for a in sys.argv[3:])}
    v, e, lum = develop(sys.argv[1], kw.get('stops', 0.), kw.get('meter', .8), kw.get('key', .16), kw.get('warm', 0.), kw.get('fixed'))
    Image.fromarray(v).save(sys.argv[2]); print(f'{sys.argv[2]}: {e:+.2f} stops from the open sky, {lum:.2g} cd/m2')
