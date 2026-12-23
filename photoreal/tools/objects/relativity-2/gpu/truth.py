"""Cases and 64-bit answers for the GPU check. python gpu/truth.py DIR writes case files; after check.mjs, python gpu/truth.py DIR read."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'moving-observer'))
import hole as H, observer as O, warp as W


def rows(s, a):
    """The four linear rows, the place and the way for struct Hole."""
    r, f, l, _, _, dr = H.ks(*s[0, 1:], a); g = lambda d: np.array(H.begin(s, np.asarray(d, float), a, f, l, dr, r)); b = g([0, 0, 0]); R = [np.append([g(e)[k] - b[k] for e in np.eye(3)], b[k]) for k in (0, 1, 2, 3)]; c, sn, cp, sp = b[4:]; return R, [1 / r, sn, c, a], [cp, sp, 1 / H.rplus(a)]


def round_table(s, n=1024):
    """Hole without spin, camera moving along the radius: (sky angle, g) at even steps of w = -ln(1 - angle/edge)."""
    f = lambda t: H.look(s, np.stack([np.cos(t), 0 * t, np.sin(t)], -1), 0., 200); lo, hi = 0., np.pi
    for _ in range(3): t = np.linspace(lo, hi, 4001); k = np.argmax(f(t)[2]); lo, hi = t[k - 1], t[k]
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (lo, m) if f(np.array([m]))[2][0] else (m, hi)
    t = lo * (1 - np.exp(-np.linspace(0, 14, n))); q, g, _, _ = f(t); p = np.unwrap(np.arctan2(q[:, 1], q[:, 0])); return lo, np.stack([p, g], -1)


def cases():
    d = np.random.default_rng(3).normal(size=(4096, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; o = []
    for b in (.1, .9, .9999, 1 - 1e-7): ax = O.unit([1., .4, -.3]); q, g = O.to_stars(d, ax * b); ga = 1 / np.sqrt((1 - b) * (1 + b)); o.append(dict(kind='flat', name=f'boost {b:g}', obs=[*ax, b, 1 - b, ga, ga * b, 0, 1, 1, 1, 1, *(ax * b), ga], ans=np.c_[q, g]))
    for a, r in ((0., 20.), (0., 1.), (0., .05), (.9, 20.), (.9, 2.), (.9, 1.), (.9, .57)):
        P = H.Path(H.start(60., 1.3, a), a, r); s = P.s[-1]; q, g, k, _ = H.look(s, d, a, 200); R, at, way = rows(s, a)
        for N in (14, 20, 28, 40): o.append(dict(kind='hole', name=f'spin {a:g} r {r:g} N {N}', hole=[*np.ravel(R), *at, *way, N], ans=np.c_[np.where(k[:, None], 0, q), np.where(k, 0, 1 / np.where(k, 1, g))]))
    for r in (6., 1., .05):
        s = H.Path(H.start(60., np.pi / 2, 0.), 0., r).s[-1]; q, g, k, _ = H.look(s, d, 0., 200); e, t = round_table(s); q = np.where(k[:, None], 0, q); o.append(dict(kind='round', name=f'table, no spin r {r:g}', rnd=[1, 0, 0, e], tab=t, ans=np.c_[q[:, 0], -q[:, 2], q[:, 1], g]))
    for v in (.5, 4.): a_, th, g, _ = W.bridge_table(W.steady(v), n=1024); q, gg, k = W.view(d, W.steady(v)); gg = np.where(k, 0, gg); q = np.where(k[:, None], 0, q); o.append(dict(kind='round', name=f'bubble {v:g}c', rnd=[1, 0, 0, -1], tab=np.c_[th, np.where(g < 1e-3, 0, g)], ans=np.c_[q, gg]))
    return d, o


if __name__ == '__main__':
    D = sys.argv[1]; os.makedirs(D, exist_ok=True)
    if len(sys.argv) == 2:
        d, C = cases(); w = np.random.default_rng(1).random(len(d)) * 6; np.c_[d, w].astype('<f4').tofile(D + '/dirs.bin'); js = []
        for i, c in enumerate(C): c.pop('ans').astype('<f8').tofile(f'{D}/ans{i}.bin'); c['tab'] = np.ravel(c.get('tab', [0, 0])).tolist(); js.append(c)
        json.dump(js, open(D + '/cases.json', 'w'), default=float)
    else:
        C = json.load(open(D + '/cases.json')); d = np.fromfile(D + '/dirs.bin', '<f4').reshape(-1, 4).astype(float); out = {}
        for i, c in enumerate(C):
            A = np.fromfile(f'{D}/ans{i}.bin', '<f8').reshape(-1, 4); G = np.fromfile(f'{D}/out{i}.bin', '<f4').reshape(2, -1, 4).astype(float)[0]
            k, j = np.linalg.norm(A[:, :3], axis=1) > .5, np.linalg.norm(G[:, :3], axis=1) > .5; ok = k & j; e = np.linalg.norm(A[:, :3] - G[:, :3], axis=1)[ok]; g = np.abs(G[:, 3] / np.where(k, A[:, 3], 1) - 1)[ok]
            out[c['name']] = dict(direction_median=float(np.median(e)), direction_99=float(np.percentile(e, 99)), g_median=float(np.median(g)), g_99=float(np.percentile(g, 99)), dark_wrong=int((k != j).sum()), of=len(k)); print('%-26s dir %.1e  99%% %.1e   g %.1e  99%% %.1e   dark wrong %d' % (c['name'], *list(out[c['name']].values())[:5]))
        json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'gpu.json'), 'w'), indent=1)
