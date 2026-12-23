"""Error against the truth, region by region. Each region is a rule on what the pixel sees (src/main.rs `map`), not a hand-drawn box.
python3 score.py METHOD[,METHOD...] [dir]   reads out/bench/PLACE.truth.lin, PLACE.map.lin, PLACE.METHOD.lin"""
import sys, os, numpy as np, camera as P
Y = P.RGB.T @ np.array([.2126, .7152, .0722])
def uv(L): X = L @ P.XYZ.T; s = X @ np.array([1, 15, 3]); return np.stack([4 * X[..., 0] / s, 6 * X[..., 1] / s], -1)
# name: place, rule(depth along eye a, depth to star t, height z, cosine to star c, open share k)
R = {'lit side': ('heap', lambda a, t, z, c, k: (a > 12) & (t < 4) & (t >= 0)), 'shaded side': ('heap', lambda a, t, z, c, k: (a > 12) & (t > 9)), 'core': ('heap', lambda a, t, z, c, k: a > 28),
     'silver lining': ('rim', lambda a, t, z, c, k: (a > .3) & (a < 6) & (c > .86)), 'backlit body': ('rim', lambda a, t, z, c, k: a > 20), 'dark creases': ('field', lambda a, t, z, c, k: (a > 12) & (k < np.quantile(k[a > 12], .2)) & (t < 12)),
     'storm underside': ('under', lambda a, t, z, c, k: (a > 20) & (t > 20)), 'gaps between clouds': ('field', lambda a, t, z, c, k: a < .02), 'cloud field, all': ('field', lambda a, t, z, c, k: a > 5), 'tower, lit': ('tower', lambda a, t, z, c, k: (a > 12) & (t < 5) & (z > 2)), 'tower, shaded': ('tower', lambda a, t, z, c, k: (a > 12) & (t > 15) & (z > 2)),
     'day-night line, orbit': ('dayline', lambda a, t, z, c, k: a > -1), 'fog from inside': ('fog', lambda a, t, z, c, k: a > 1), 'twilight': ('dusk', lambda a, t, z, c, k: a > 5), 'moonlight': ('moon', lambda a, t, z, c, k: a > 5), 'lightning inside': ('flash', lambda a, t, z, c, k: a > 12)}
def box(a, k): h, w = a.shape[0] // k * k, a.shape[1] // k * k; return a[:h, :w].reshape(h // k, k, w // k, k, -1).sum((1, 3))
def score(name, m, d='out/bench', k=8):
    """Bias and rms of brightness in %, rms colour in uv x 1000, over blocks of k x k pixels; last: what the truth's own noise gives."""
    pl, rule = R[name]; T, S = P.load(f'{d}/{pl}.truth.lin'); f = f'{d}/{pl}.{m}.lin'
    if not os.path.exists(f) or not os.path.exists(f"{d}/{pl}.map.lin"): return None
    M = P.D.load(f'{d}/{pl}.map.lin'); w = rule(M[..., 0], M[..., 1], M[..., 2], M[..., 3], M[..., 5])[..., None].astype(float); A = P.load(f)[0]
    n = box(w, k); g = n[..., 0] >= .15 * k * k; t, a = (box(x * w, k)[g] / n[g] for x in (T, A)); e = np.sqrt(box((S * w)**2, k)[g]) / n[g]
    if not g.sum(): return None
    ok = (np.abs(e) @ np.abs(Y)) / 1.4 < .3 * np.maximum(t @ Y, 1e-30); t, a, e = t[ok], a[ok], e[ok]                  # blocks the truth itself hardly knows are left out
    if not len(t): return None
    b, q = t @ Y, a @ Y; r = q / b - 1; W = b / b.mean() * 0 + 1
    noise = np.sqrt(np.mean(((np.abs(e) @ np.abs(Y)) / b)**2)) / 1.4; return 100 * (q.sum() / b.sum() - 1), 100 * np.sqrt(np.average(r**2, weights=W)), 1e3 * np.sqrt(np.mean(np.sum((uv(a) - uv(t))**2, -1))), 100 * noise, len(b)
if __name__ == '__main__':
    ms = sys.argv[1].split(','); d = sys.argv[2] if len(sys.argv) > 2 else 'out/bench'; print(f'{"region":22s}' + ''.join(f'{m:>20s}' for m in ms) + '   noise  blocks'); tot = {m: [] for m in ms}
    for n in R:
        if not os.path.exists(f'{d}/{R[n][0]}.truth.lin'): continue
        s = [score(n, m, d) for m in ms]; print(f'{n:22s}' + ''.join(f'{x[0]:+7.1f}{x[1]:6.1f}{x[2]:6.1f} ' if x else f'{"-":>20s}' for x in s) + (f'{[x for x in s if x][0][3]:8.1f}{[x for x in s if x][0][4]:6d}' if any(s) else ''))
        for m, x in zip(ms, s): tot[m] += [x] if x else []
    print(f'{"mean":22s}' + ''.join(f'{np.mean([abs(x[0]) for x in tot[m]]):7.1f}{np.mean([x[1] for x in tot[m]]):6.1f}{np.mean([x[2] for x in tot[m]]):6.1f} ' for m in ms))
