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
