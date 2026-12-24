"""Bodies alone against plain air, for shaping. python3 studio.py OUT.png W kind[:seed[:yaw[:pitch]]] ..."""
import sys, time
import numpy as np
import sky as K, draw as D
from PIL import Image
TINY = ((96, 8., 24, 48, 16), (96, 40., 16, 48, 12))
def studio(world='fairlead', sun=(24, 60)): return K.Sky(world, [('cover', 0, .25, 0)], sun, blocks=TINY, verbose=False, rounds=6)
def shot(s, a, W, H, yaw=0., pitch=4., spp=4, zoom=1., level=.2, black=False, at=None):
    h = D.Herd(s, [dict(a, x=0, y=0, z=30.)]); q = h.S.info[0]; k = q['size'] * a.get('size', 1.) / 1e3; lo, hi = q['low'] * k, q['high'] * k; c = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2; A = D.axes(a.get('yaw', 0.)); c = c @ A if at is None else np.array(at) * k @ A; fov = 30.; d = r / np.tan(np.radians(fov / 2)) * W / H * .80 / zoom; ya, pi = np.radians([yaw, pitch]); f = np.array([np.cos(pi) * np.sin(ya), np.cos(pi) * np.cos(ya), np.sin(pi)]); e = c - f * d + [0, 0, 30.]
    A = s.look(W, H, (*e, yaw, pitch, fov), h, spp=2, more=0 if black else spp); X = s.light(A)
    if black: return np.repeat(np.exp(-0 * A[..., 19:20]) * (A[..., 19:20] < .5), 3, -1), 2 * r * 1e3
    return K.develop(X, level=level), 2 * r * 1e3
if __name__ == '__main__':
    out, W = sys.argv[1], int(sys.argv[2]); s = studio(); T = []; H = W
    for a in sys.argv[3:]:
        t = time.time(); v = a.split(':'); g = lambda i, d: float(v[i]) if len(v) > i and v[i] else d; im, r = shot(s, dict(kind=v[0], seed=int(g(1, 0)), yaw=0, t=3., wind=[40., 3.]), W, H, yaw=g(2, 60), pitch=g(3, 4), zoom=g(4, 1)); T.append(D.words(D.u8(im), [f'{v[0]} {int(g(1, 0)) or ""}', f'{r:.0f} m across' if r > 20 else f'{r:.1f} m across'], size=15)); print(a, f'{time.time() - t:.1f} s', flush=True)
    n = min(len(T), 4 if len(T) > 6 else 3); im = Image.new('RGB', (n * W, -(-len(T) // n) * H)); [im.paste(t, ((i % n) * W, i // n * H)) for i, t in enumerate(T)]; im.save(out)
