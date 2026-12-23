"""The camera of a fall: which hole, which way in, where it looks, what is switched on. One call per frame."""
import math, os
import numpy as np
import hole as H, gas as G, sky2 as Y, camera as C, spectra as S
TURN = np.array([[1, 0, 0], [0, .94, -.34], [0, .34, .94]])
_sky = None
def sky():
    global _sky
    if _sky is None: _sky = Y.Sky(int(os.environ.get('SKYW', 3072)))
    return _sky
B = np.array([[1., 0, 0], [0, 0, -1.], [0, 1., 0]])          # picture axes: x out, y round with the spin, z up -> carried axes (out, theta, phi)
smooth = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(np.clip(x, 0, 1))


def aim(yaw, pitch):
    """Degrees. yaw 0 looks at the hole, 90 along the spin direction, 180 straight out; pitch up."""
    y, p = math.radians(yaw), math.radians(pitch); return np.array([-math.cos(y) * math.cos(p), math.sin(y) * math.cos(p), math.sin(p)])


class Fly:
    def __init__(self, a=0., th=math.radians(84), r0=60., E=1., L=0., rend=.01, gas=None, turn=TURN):
        self.a, self.gas, self.turn = a, gas, turn; self.path = H.Path(H.start(r0, th, a, E, L), a, rend)
    def state(self, r): return self.path.at(self.path.time_of(r))
    def frame(self, s, cam, on=1., ss=1, N=36, m=3, sig=.5, stars=True, colour=None, beaming=None, t0=0.):
        """on: 1 everything the camera's motion does, 0 none of it (bent sky only), anything between slides."""
        c = on if colour is None else colour; b = on if beaming is None else beaming; q = H.still(s, self.a, on) if on < 1 else s; r = H.ks(*s[0, 1:], self.a)[0]; x = r / H.rplus(self.a); ref = 1 - float(smooth((x - 1) / .4)); q = q.copy(); q[0, 0] += t0
        if self.gas is None:
            def f(d, k): Q, g, dark, _ = H.look(q, d @ B.T, self.a, N); o = np.ones(g.shape); return Q, g, dark, o, np.zeros(d.shape)
        else:
            def f(d, k): return G.look(q, d @ B.T, self.gas, N, cam.pix, c, b, seed=k + 1, ref=ref) if k >= 0 else (lambda z: (z[0], z[1], z[2], None, None))(H.look(q, d @ B.T, self.a, N))
        return Y.view(sky(), cam, f, c, b, ss, m, sig, self.turn, stars)


def meter(x, pc=90, head=30.):
    """Light level printed at middle grey: the pc-th percentile, but never so low that the brightest half percent is burnt out."""
    y = x[..., 1]; y = y[y > 0]
    if y.size < 100: return 1e-6
    a, b, c = np.percentile(y, [pc, 99.5, 99.95]); return float(max(a, b / head, c / (head * 25)))


# ---- glare with no edges: light just outside the frame still scatters into it -----------------------------------------------------
def around(cam, render, ss=2):
    """The same view, twice as wide, at an eighth of the sharpness, fading to nothing at its
    own edge so that a bright thing outside comes in gradually. render(cam, ss) -> XYZ."""
    w = C.Camera.__new__(C.Camera); w.__dict__.update(cam.__dict__); w.w, w.h, w.pix = cam.w // 4, cam.h // 4, cam.pix * 8; x = render(w, ss)
    f = lambda n: (lambda t: np.cos(np.pi / 2 * np.clip(t, 0, 1))**2)((np.abs((np.arange(n) + .5) / n * 2 - 1) - .5) / .5); return x * np.minimum(f(w.h)[:, None], f(w.w)[None])[..., None]


def _kernel(h, w, step, amount, total=None):
    y = np.minimum(np.arange(h), h - np.arange(h))[:, None]; x = np.minimum(np.arange(w), w - np.arange(w))[None]; t = np.hypot(x, y) * step * 57.3; q = [(t**2 + .06**2)**-1.5, 1 / (t**2 + .35**2), np.exp(-t / 9.)]; s = total or [v.sum() for v in q]; return sum(amount * a * v / z for a, v, z in zip((.055, .04, .012), q, s)), s


def glare(x, pix, amount, wide=None):
    """First pass's glare (camera.glare), without wrapping round the picture's edges and with the light of the surroundings."""
    x = np.nan_to_num(np.maximum(x, 0)).astype(np.float32); h, w = x.shape[:2]; step = min(pix, 1.2e-3); k, s = _kernel(2 * h, 2 * w, step, amount); k[0, 0] += 1 - k.sum(); K = np.fft.rfft2(k.astype(np.float32)); o = np.stack([np.fft.irfft2(np.fft.rfft2(x[..., c], (2 * h, 2 * w)) * K, (2 * h, 2 * w))[:h, :w] for c in range(3)], -1)
    if wide is not None:
        q = np.nan_to_num(np.maximum(wide, 0)).astype(np.float32); a, b = q.shape[:2]; q[a // 4:a - a // 4, b // 4:b - b // 4] = 0; k, _ = _kernel(2 * a, 2 * b, step * 8, amount, [v / 64 for v in s]); K = np.fft.rfft2(k); g = np.stack([np.fft.irfft2(np.fft.rfft2(q[..., c], (2 * a, 2 * b)) * K, (2 * a, 2 * b))[:a, :b] for c in range(3)], -1).clip(0)
        v, u = np.clip((np.arange(h) + .5) / 8 + a / 2 - h / 16 - .5, 0, a - 1.001), np.clip((np.arange(w) + .5) / 8 + b / 2 - w / 16 - .5, 0, b - 1.001); j, i = v.astype(int), u.astype(int); v, u = (v - j)[:, None, None], (u - i)[None, :, None]; o += ((g[j][:, i] * (1 - u) + g[j][:, i + 1] * u) * (1 - v) + (g[j + 1][:, i] * (1 - u) + g[j + 1][:, i + 1] * u) * v).astype(np.float32)
    return o.clip(0)


def develop(x, pix, key, amount=.35, wide=None): return C.film(S.rgb(glare(x, pix, amount, wide)) / _WHITE * (.18 / key))
_w = S.rgb(S.blackbody(5500.)); _WHITE = _w / (_w @ [.2126, .7152, .0722])
