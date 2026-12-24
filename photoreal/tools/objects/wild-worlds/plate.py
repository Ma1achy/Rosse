"""A gas giant's own cloudscape as a backdrop with depth, for the shared tracer. Everything in it is made by ../giant-descent; this file only points its camera and writes the light down.
python3 plate.py OUTDIR W H SPP name[,name]     names are the keys of SHOTS
Needs giant-descent, planet-giants, planet-atmospheres and ringed-giants side by side: in ../, or in the folder ROSSE_GIANTS. Presolve jupiter there first."""
import os, sys
import numpy as np
at = os.environ.get('ROSSE_GIANTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.join(at, 'giant-descent'))
import scene as SC, model as M
# The world aloft: a giant as far from its star as Earth is from the Sun, so warm that its clouds are water (Sudarsky and others 2000, class II). Rich in water, so the clouds stand on a base of one bar and 288 K. Its weather map is Jupiter's, solved by planet-giants.
ALOFT = M.World(M.decks.Record('aloft', 10.5, 1.65e-4, 5.8e7, 1150., 1.5, 20., .62, 2.35, None, 291.), 'jupiter', haze=.10, haze_red=.12, haze_p=(.6, .05), haze_r=.3, star=(5772., 1., 1.09), CH4=3e-4, dye=.05)
# x, y, z in the model's unit of length (3.6 km here), yaw from north to east, pitch, field; star: height, bearing from north
SITE = (-92.587, -17.498); SUN = (27., 165.)
SHOTS = dict(wide=(70, 70, 10, 280, 0, 66), eye=(60, 40, 2, 298, 5, 66), low=(40, 0, -10, 300, 16, 72), high=(70, 70, 34, 280, -8, 62), away=(40, 0, -10, 338, 9, 66), north=(20, -20, -4, 12, 8, 66), top=(70, 70, 2, 312, 6, 66), near=(40, 0, -4, 284, 8, 60), orbit=(0, -7000, 40000, -4, -82, 50))
UNIT = 19.6 / 1.28e5            # cd/m2 to the tracer's unit: full sun is 19.6 there and 1.28e5 lux
def put(path, X, depth=None):
    H, W = X.shape[:2]; o = np.empty((H, W, 4), '<f4'); o[..., :3] = np.maximum(X, 0) * UNIT; o[..., 3] = 1e9 if depth is None else depth
    with open(path, 'wb') as f: np.array([W, H], '<u4').tofile(f); o.tofile(f)
def around(s, x, y, z, n=48):
    """Light from every side, for what hangs in it: six square views laid out by bearing and height."""
    F = {}; e = np.linspace(np.pi / 2, -np.pi / 2, n * 2 + 1)[:-1] - np.pi / n / 4; a = (np.arange(n * 4) + .5) / (n * 4) * 2 * np.pi; E, A = np.meshgrid(e, a, indexing='ij'); d = np.stack([np.cos(A) * np.cos(E), np.sin(A) * np.cos(E), np.sin(E)], -1); out = np.zeros(d.shape)
    for yaw, pitch in [(0, 0), (90, 0), (180, 0), (270, 0), (0, 89.9), (0, -89.9)]:
        X = s.light(s.raw(n, n, x, y, z, yaw=yaw, pitch=pitch, fov=90, spp=2)); eye, r, up, f, tn = s.cam; f, r, up = (np.asarray(v, float) for v in (f, r, up)); q = d @ f; ok = q > 1e-3; u = np.where(ok, d @ r / np.where(ok, q, 1), 9) / tn; v = np.where(ok, d @ up / np.where(ok, q, 1), 9) / tn; m = (np.abs(u) <= 1.001) & (np.abs(v) <= 1.001); i = np.clip(((1 - v) / 2 * n).astype(int), 0, n - 1); j = np.clip(((u + 1) / 2 * n).astype(int), 0, n - 1); out[m] = X[i[m], j[m]]
    top = np.percentile(out, 99.7); return np.minimum(out, top)      # the star itself is a light of its own in the tracer
if __name__ == '__main__':
    out, W, H, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True); s = SC.Scene(ALOFT, *SITE, sun=SUN, blocks=SC.NEAR); s.m.say(); u = s.u
    for n in sys.argv[5].split(','):
        x, y, z, yaw, pitch, fov = SHOTS[n]; A = s.raw(W, H, x * u, y * u, z * u, yaw=yaw, pitch=pitch, fov=fov, spp=spp); X = s.light(A); print(n, 'bar', round(s.bar(z * u), 2), 'K', round(s.kelvin(z * u)), 'cd/m2', X.mean((0, 1)).round(0), 'km', np.percentile(A[..., 17], [5, 50, 95]).round(0), flush=True)
        put(f'{out}/{n}.plate', X, np.where(A[..., 17] > 0, A[..., 17] * 1000, 1e9)); put(f'{out}/{n}.pano', around(s, x * u, y * u, z * u)); SC.save(f'{out}/{n}.png', SC.develop(X, SC.meter(X, .24)))
