"""The one developing step: linear light in, a picture out. Every tracer's film, and the source of the engine's one display table (lut.py).

Order, as in a camera:  lens (fall-off, glare, halation)  ->  exposure for the lit subject  ->  fixed daylight balance  ->  film curve that keeps hue  ->  grain  ->  8 bits.
Nothing here looks at the picture as a whole and evens it out. `lift`, the old shadow setting, is kept as an option and is 0.
FILMS holds what differs by kind of place, and nothing else does: `ground` under a sky, `space` for hard sun and black.

python3 film.py in.raw|in.f32|in.npy out.png [key=value ...]      keys: the fields of Film, and meter=x0,y0,x1,y1 (shares of the frame)
"""
import sys, dataclasses, numpy as np
from PIL import Image
LUM = np.array([.2126, .7152, .0722])
GREY = .18
# White of each tracer: its own light of home's clear day, sun 45 degrees up, on open level ground (MEASURED: sky and sun at 45 degrees, haze .12 to .13, read from the tracers themselves). FIXED: never taken from the scene, so evening stays warm.
WHITE = dict(living=(1.040, .999, .890), photo=(1.055, .990, .935), space=(1., 1., 1.), orbit=(1., 1., 1.))

@dataclasses.dataclass
class Film:
    meter: tuple | None = None   # box holding the lit subject; None: the lit part of the frame is found by `lit_key`
    zone: float = 0.             # stops above (+) or below (-) middle grey at which the subject is printed
    stops: float = 0.            # as `zone`, for bracketing by hand
    gain: float | None = None    # exposure given outright (a clip, or a pair that must share one)
    contrast: float = 1.40       # slope of the curve at middle grey, log against log
    latitude: float = 5.5        # stops above middle grey that reach white
    toe: float = .0012           # light lost at the foot, so that the deepest shade is black
    glare: float = .012          # share of all light the lens throws over the frame (good modern lens 1 to 3 %)
    halation: float = .003       # share that goes back through the film and returns red, close round the brightest parts
    lens: float = 0.             # focal length on 36 mm; > 0 gives the lens's own fall-off
    white: str = 'living'
    warm: float = 0.             # 0 daylight film; 1 would take the colour of `light` out altogether. For a second picture only
    light: tuple | None = None
    grain: float = .008          # of the display scale, at middle grey
    lift: float = 0.             # OFF. the old shadow setting
    sat: float = 1.
    seed: int = 1
    soft: float = 0.             # blur of lens and film before the curve, pixels, one sigma, so that a bright thin rod is a line and not steps
FILMS = dict(ground=dict(), space=dict(white='space', latitude=4.3, grain=.006, glare=.010, soft=.65))

def load(path):
    """Any of the three tracers' files -> light (h, w, 3), header."""
    if path.endswith('.npy'): return np.load(path).astype(np.float64), dict(white='space')
    b = open(path, 'rb').read(); w, h = (int(v) for v in np.frombuffer(b[:8], '<u4')); n = (len(b) - 44) / 4 / (w * h)
    if path.endswith('.lin'): a = np.frombuffer(b[8:], '<f4').reshape(h, w, 4); return a[..., :3].astype(np.float64), dict(white='orbit', clear=a[..., 3])
    if len(b) == 8 + 12 * w * h: return np.frombuffer(b[8:], '<f4').reshape(h, w, 3).astype(np.float64), dict(white='space')
    if n == 4: a = np.frombuffer(b[44:], '<f4').reshape(h, w, 4); m = np.frombuffer(b[8:44], '<f4'); return a[..., :3].astype(np.float64), dict(white='living', sun=m[:3], sky=m[3:6], up=float(m[6]), depth=a[..., 3])
    a = np.frombuffer(b[8:8 + 12 * w * h], '<f4').reshape(h, w, 3); return a.astype(np.float64), dict(white='photo', light=np.frombuffer(b[8 + 12 * w * h:], '<f4')[:3])

def _spread(a, kernels):
    """Convolves each colour with its kernel given as f(r2), whole and summing to 1, by FFT; the frame's edge is mirrored, so light is neither made nor lost."""
    from scipy import fft
    h, w = a.shape[:2]; H, W = 2 * h, 2 * w; y = np.fft.fftfreq(H)[:, None] * H; x = np.fft.fftfreq(W)[None] * W; r2 = (x * x + y * y).astype(np.float32); o = np.empty_like(a); K = {}
    for c in range(3):
        k = kernels[c]
        if id(k) not in K: K[id(k)] = fft.rfft2(k(r2), workers=4)
        p = np.concatenate([a[..., c], a[::-1, :, c]], 0); p = np.concatenate([p, p[:, ::-1]], 1).astype(np.float32); o[..., c] = fft.irfft2(fft.rfft2(p, workers=4) * K[id(k)], s=(H, W), workers=4)[:h, :w]
    return np.maximum(o, 0)

def lens(a, f):
    """Fall-off toward the corners and scattered light. Wings fall as 1/r^3 (space round a bright point), halation is a soft red ring a few pixels wide."""
    h, w = a.shape[:2]
    if f.lens > 0: y, x = np.mgrid[:h, :w]; r2 = ((x - w / 2) ** 2 + (y - h / 2) ** 2) * (36. / w / f.lens) ** 2; a = a * ((1 + r2) ** -.8)[..., None]
    if f.soft > 0:
        from scipy.ndimage import gaussian_filter as G
        a = np.stack([.88 * G(a[..., c], f.soft) + .12 * G(a[..., c], f.soft * 3) for c in range(3)], -1)
    if f.glare <= 0 and f.halation <= 0: return a
    s = w / 1600
    def kernel(hal):
        def k(r2):
            q = np.zeros_like(r2); q[0, 0] = 1 - f.glare - hal
            for size, part in ((2.2 * s, .40), (14 * s, .35), (90 * s, .25)): g = (1 + r2 / size ** 2) ** -1.5; q += f.glare * part * g / g.sum()
            if hal > 0: g = np.exp(-r2 / (2 * (5 * s) ** 2)) + .25 * np.exp(-r2 / (2 * (13 * s) ** 2)); q += hal * g / g.sum()
            return q
        return k
    r, g, b = kernel(f.halation), kernel(f.halation * .25), kernel(0.); return _spread(a, (r, g, b))

def lit_key(L):
    """Log-mean light of the lit part of a frame: of all pixels below the brightest 2 %, those within 3 stops of the top. A spot meter on what the sun strikes, not a mean of the frame."""
    l = np.log2(np.maximum(L, 1e-12)); top = np.percentile(l, 98); k = (l <= top) & (l > top - 3); return 2 ** l[k].mean() if k.any() else 2 ** top
def exposure(a, f):
    if f.gain is not None: return f.gain
    L = a @ LUM
    if f.meter is not None: h, w = L.shape; x0, y0, x1, y1 = f.meter; q = L[int(y0 * h):max(int(y1 * h), int(y0 * h) + 1), int(x0 * w):max(int(x1 * w), int(x0 * w) + 1)]; key = np.exp(np.log(np.maximum(q, 1e-12)).mean())
    else: key = lit_key(L)
    return GREY / key * 2 ** (f.zone + f.stops)

def tone(y, f):
    """Film's response to light alone. Middle grey stays exactly, `latitude` stops above it is white, the foot goes to black, steepness set by `contrast`. Rises everywhere. Closed form: x^p / (x^p + k), scaled."""
    p = f.contrast; G, W = GREY ** p, (GREY * 2 ** f.latitude) ** p; k = (1 - GREY) * W * G / (GREY * W - G); x = np.maximum(y - f.toe, 0) * (GREY / (GREY - f.toe)) + 1e-9; q = x ** p; return np.clip(q / (q + k) * (W + k) / W, 0, 1)
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]]); I1, I2 = np.linalg.inv(M1), np.linalg.inv(M2)
def oklab(x): return np.cbrt(np.maximum(x, 0) @ M1.T) @ M2.T
def unlab(v): return (v @ I2.T) ** 3 @ I1.T
def curve(x, f):
    """Light (h, w, 3) to display light. Brightness goes through `tone`; hue is held in Oklab; colour thins as the film nears white, as dyes do, and is eased back only where the screen could not show it."""
    y = np.maximum(x @ LUM, 1e-9)[..., None]; t = tone(y, f); full = x * (t / y); v = oklab(full); fade = 1 - np.clip((t - .55) / .45, 0, 1) ** 1.6 * .92
    ab = v[..., 1:] * fade * f.sat; L = np.cbrt(t)     # Oklab lightness of a grey of light t: the picture's light is set by the curve, not by its colour
    ok = lambda k: unlab(np.concatenate([L, ab * k], -1)); lo, hi = np.zeros_like(t), np.ones_like(t); o = ok(hi); bad = ((o < -1e-4) | (o > 1.0001)).any(-1)
    if bad.any():
        Lb, abb, l, h = L[bad], ab[bad], lo[bad], hi[bad]
        for _ in range(9): m = (l + h) / 2; q = unlab(np.concatenate([Lb, abb * m], -1)); out = ((q < 0) | (q > 1)).any(-1, keepdims=True); h = np.where(out, m, h); l = np.where(out, l, m)
        o[bad] = unlab(np.concatenate([Lb, abb * l], -1))
    return np.clip(o, 0, 1)
def screen(v): return np.where(v <= .0031308, 12.92 * v, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055)
def grain(v, f):
    """Silver grain: strongest in the middle tones, none in black or white, mostly alike in the three layers, a little over a pixel wide at 1600."""
    if f.grain <= 0: return v
    from scipy.ndimage import gaussian_filter
    r = np.random.default_rng(f.seed); h, w = v.shape[:2]; s = .55 * w / 1600; g = gaussian_filter(r.standard_normal((h, w)), s) ; g /= g.std(); c = np.stack([gaussian_filter(r.standard_normal((h, w)), s) for _ in range(3)], -1); c /= c.std(); y = (v @ LUM)[..., None]
    return v + (0.85 * g[..., None] + .5 * c) * f.grain * 2 * np.sqrt(np.clip(y * (1 - y), 0, .25))
def lone(a, far=4.):
    """One pixel far brighter than all round it is the luck of a few paths: brought down to its third brightest neighbour. Loses that light; off for stars."""
    y = a @ LUM; p = np.pad(y, 1, mode='edge'); h, w = y.shape; third = np.sort(np.stack([p[1 + j:1 + j + h, 1 + i:1 + i + w] for j in (-1, 0, 1) for i in (-1, 0, 1) if i or j]), 0)[5]
    return a * np.where(y > far * third + 1e-6, third / np.maximum(y, 1e-12), 1)[..., None]

def develop(a, f=None, spots=True):
    """-> 8-bit picture. `develop.gain` holds the exposure used."""
    f = f or Film(); a = np.nan_to_num(np.maximum(np.asarray(a, float), 0)); a = lone(a) if spots else a; g = exposure(a, f); develop.gain = g; a = lens(a, f) * g; w = np.array(WHITE[f.white]); a = a / (w / (w @ LUM))
    if f.warm and f.light is not None: t = np.array(f.light) / w; a = a / (1 + f.warm * (t / (t @ LUM) - 1))
    if f.lift: import importlib.util as U; q = U.spec_from_file_location('old', __file__.rsplit('/', 2)[0] + '/objects/living-ground/develop.py'); m = U.module_from_spec(q); q.loader.exec_module(m); a = m.local(a, f.lift)
    v = grain(screen(curve(a, f)), f); d = np.random.default_rng(f.seed + 7).random(v.shape) - .5; return np.clip(v * 255 + .5 + d, 0, 255).astype(np.uint8)

def spread(img):
    """Shares of a finished picture near black (under 5 % of the screen's scale) and near white (over 95 %), its middle, and the stops between its 5th and 95th hundredth in displayed light."""
    v = np.asarray(img)[..., :3] / 255.; l = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4) @ LUM; s = screen(l); lo, hi = np.percentile(l, [5, 95]); return dict(black=float((s < .05).mean()), white=float((s > .95).mean()), middle=float(np.median(s)), stops=float(np.log2(max(hi, 1e-4) / max(lo, 1e-4))))
def options(args):
    k = {}; T = {q.name: q for q in dataclasses.fields(Film)}
    for a in args:
        n, v = a.split('=', 1)
        if n == 'meter': k[n] = tuple(float(x) for x in v.split(','))
        elif n == 'white': k[n] = v
        elif n == 'light': k[n] = tuple(float(x) for x in v.split(','))
        elif n == 'seed': k[n] = int(v)
        elif n in T: k[n] = float(v)
        else: raise SystemExit('no such key: ' + n)
    return k
def main(args):
    a, m = load(args[0]); k = {**FILMS['space' if m['white'] == 'space' else 'ground'], **options(args[2:])}; k.setdefault('white', m['white']); r = develop(a, Film(**k), spots=m['white'] != 'space'); Image.fromarray(r).save(args[1]); s = spread(r); print(f"{args[1].rsplit('/', 1)[-1]}: exposure {develop.gain:.4g}; near black {s['black']:.1%}, near white {s['white']:.1%}, middle {s['middle']:.2f}, 5-95 % {s['stops']:.1f} stops")
if __name__ == '__main__': main(sys.argv[1:])
