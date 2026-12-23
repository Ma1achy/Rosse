"""Ten seconds from outside down to the gap. python flight.py render <first> <last> [step] | film. One still system: at this speed nothing turns.
Frames are kept linear and exposed afterwards with a slow eye. The path is one smooth curve in ln distance from the planet."""
import sys; from look import *; import scenes
N = 240; WD = int(os.environ.get('FW', 960)); HT = WD * 5 // 8; D = 'out/flight' + ('' if WD == 960 else '-test')


def path(f, p):
    """Eye, target, field of view at f = 0..1. p: planet's place."""
    r = math.hypot(p[0], p[1]); a = math.atan2(p[1], p[0]); g = lambda R, b, z: np.array([R * math.cos(b), R * math.sin(b), z])
    from scipy.interpolate import PchipInterpolator as I
    k = np.array([0, .22, .45, .64, .80, .91, 1.]); s = f * f * (3 - 2 * f) * .55 + f * .45; q = lambda v: float(I(k, v)(s))
    R = math.exp(q(np.log([3000, 1250, 420, 175, 104, r + 9.0, r - 4.6]))); b = a + q([-1.5, -1.25, -.90, -.62, -.36, -.20, -.10]); z = math.sinh(q(np.arcsinh([1500, 640, 235, 88, 34, 9.5, 2.1]))); m = q([0, 0, .12, .55, .95, 1, 1])
    end = g(r + 7 * q([0, 0, 0, 0, 0, .15, 1.]), a + .13 * q([0, 0, 0, 0, 0, .3, 1.]), .3); return g(R, b, z), end * m, q([40, 42, 48, 54, 58, 60, 62])


def scene(): s = scenes.make('giants', jet(lum=1e-4), shape=(576, 144, 640), octaves=4); p = s.planets[1]['pos']; r = math.hypot(p[0], p[1]); a = math.atan2(p[1], p[0]); s.zoom(.45 * r, 2.7 * r, a + .02, .72, lat=.40, shape=(480, 240, 760), octaves=5); return s, p


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    if sys.argv[1] == 'render':
        a, b, st = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 1; s, p = scene(); F = field()
        for n in range(a, b, st):
            if os.path.exists(f'{D}/{n:03d}.npz'): continue
            eye, at, fv = path(n / (N - 1), p); c = Camera(eye, at, fov=fv, w=WD, h=HT); im = s.image(c, EYE, passes=1, q=1.0, fine=1 if n > .72 * N else 0, bg=sky_fixed(c, EYE, F, glow=.4, boost=3.), seed=n + 1); pts = np.array([(x, y, *f) for x, y, f in s.points]); np.savez(f'{D}/{n:03d}.tmp.npz', img=im.astype('f4'), pts=pts); os.replace(f'{D}/{n:03d}.tmp.npz', f'{D}/{n:03d}.npz')
    else:
        from scipy.ndimage import gaussian_filter1d
        fs = sorted(f for f in os.listdir(D) if f.endswith('.npz') and 'tmp' not in f); m = np.array([np.log(np.percentile(V.lum(np.load(f'{D}/{f}')['img'][::3, ::3]), np.interp(int(f[:3]) / N, [0, .15, .4, 1], [97, 94, 84, 80]))) for f in fs]); m = np.exp(gaussian_filter1d(m, 9 * len(fs) / N, mode='nearest'))
        for f, q in zip(fs, m):
            z = np.load(f'{D}/{f}'); s = type('S', (), {})(); s.points = [(r[0], r[1], r[2:]) for r in z['pts']]; c = Camera((1, 0, 0), w=WD, h=HT); finish('f', z['img'].astype(float), s, c, mid=q, save=False).save(f'{D}/{f[:-4]}.png')
