"""Our nebulae against the surveys, each seen with that survey's own blur and limits.
python compare.py table DIR   (DIR holds before-first-*.json, made by dump.ts on cloud/nebula-census, and after-*.json)"""
import glob, json, sys
import numpy as np
TOUCH = 0.8  # outlines this near, in sums of radii, cannot be parted by an isophote [A]
HA = 1.366e-12  # erg of H-alpha per ionising photon used by hydrogen, 1e4 K

def load(d, stem):
    out = {}
    for f in sorted(glob.glob(f'{d}/{stem}-*.json')): out.update(json.load(open(f)))
    return out

def seen(g, res, lmin=0., em_min=20., limit=60000):
    """The regions a survey would list: outlines on the sky that touch a brighter region's, or lie closer than `res` pc to it, are one with it (an isophote cannot part them). em_min: faintest mean emission measure, pc cm^-6 [A]."""
    r = np.array(g['regions'], float)
    if not len(r): return np.zeros((0, 6))
    r = r[np.argsort(-r[:, 3])][:limit]; pc = 1000 * g['kpc']; x, y, L, R = r[:, 0] * pc, r[:, 1] * pc, r[:, 3].copy(), r[:, 4].copy()
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    # Pairs that touch: small ones by the tree at a common reach, the few wide ones one by one.
    t, wide = cKDTree(np.c_[x, y]), 25.; p = t.query_pairs(max(res, 2 * wide), output_type='ndarray'); p = p[(R[p] <= wide).all(1)]; p = [p]
    for i in np.where(R > wide)[0]: q = np.array(t.query_ball_point((x[i], y[i]), max(res, R[i] + min(R.max(), 300)))); p.append(np.c_[np.full(len(q), i), q])
    p = np.concatenate(p).astype(int); d = np.hypot(x[p[:, 0]] - x[p[:, 1]], y[p[:, 0]] - y[p[:, 1]]); p = p[d < np.maximum(res, R[p].sum(1) * TOUCH)]
    lab = connected_components(coo_matrix((np.ones(len(p)), (p[:, 0], p[:, 1])), shape=(len(r),) * 2), directed=False)[1]
    lum = np.bincount(lab, L); first = np.unique(lab, return_index=True)[1]; out = np.c_[x[first], y[first], lum, np.zeros(len(first)), r[first, 5], r[first, 2] * pc]
    # Size: of the circle with the outlines' joint area, at most their sum.
    area = np.bincount(lab, R ** 2); reach = np.zeros(len(first)); np.maximum.at(reach, lab, np.hypot(x - x[first][lab], y - y[first][lab]) + R); out[:, 3] = np.hypot(np.minimum(np.sqrt(area), reach), .5 * res)
    o = np.array(out); em = 3 * o[:, 2] / HA / (4 * np.pi * 2.59e-13 * (o[:, 3] * 3.0857e18) ** 3) * 4 / 3 * o[:, 3]
    return o[(o[:, 2] >= lmin) & (em > em_min)]

def near(g, reach=185):
    """The most light inside a circle of that radius, pc."""
    r = np.array(g['regions'], float)
    if not len(r): return np.nan
    x = r[:, :2] * 1000 * g['kpc']; return max(r[np.hypot(*(x - c).T) < reach, 3].sum() for c in x[np.argsort(-r[:, 3])[:60]])
def slope(L, lo, hi=np.inf):
    """dN/dL ~ L^-a above lo, by maximum likelihood; error a/sqrt(N)."""
    x = L[(L > lo) & (L < hi)]
    if len(x) < 5: return np.nan
    if np.isinf(hi): return 1 + len(x) / np.log(x / lo).sum()
    a = np.linspace(.3, 4, 741); k = 1 - a; k[abs(k) < 1e-6] = 1e-6
    ll = len(x) * np.log(k / (hi ** k - lo ** k)) if False else len(x) * (np.log(np.abs(k)) - np.log(np.abs(hi ** k - lo ** k))) - a * np.log(x).sum()
    return a[np.argmax(ll)]
def efold(D, lo):
    x = D[D > lo]; return (x - lo).mean() if len(x) > 10 else np.nan
med = lambda x: np.median(x) if len(x) else np.nan

# survey: resolution pc, luminosity limit erg/s, where the bright-end slope is fitted. The rest: observed value, its note.
SURVEY = {'m31': (4, 1e34, 10 ** 36.7), 'm33': (8, 3e34, 10 ** 36.8), 'lmc': (5, 1e35, 1e37), 'smc': (5, 1e35, 1e37), 'milky_way': (3, 3e35, 1.4e36)}
OBS = {
 ('m31', 'number'): '3691 (Azimlu 2011)', ('m31', 'slope'): '2.52 +- 0.07', ('m31', 'log L max'): '38.34', ('m31', 'diffuse'): '0.40',
 ('m33', 'number'): '2338 (Hodge 1999)', ('m33', 'slope'): '2.40 +- 0.15', ('m33', 'log L max'): '39.6 (P)', ('m33', 'diffuse'): '0.35-0.45', ('m33', 'D0 pc'): '32 +- 1',
 ('lmc', 'slope'): '1.75 +- 0.15', ('lmc', 'log L max'): '39.7', ('smc', 'slope'): '1.88 +- 0.09',
 ('milky_way', 'number'): '2210 known, 8400 with candidates', ('milky_way', 'slope'): '1.75 +- 0.01', ('milky_way', 'height pc'): '30',
}
def row(name, g):
    res, lmin, fit = SURVEY.get(name, (5, 1e35, 1e37)); o = seen(g, res, lmin); L, D = o[:, 2], 2 * o[:, 3]
    r = np.array(g['regions'], float)
    q = {'number': len(o), 'slope': slope(L, fit), 'log L max': np.log10(L.max()) if len(L) else np.nan, 'diffuse': g['diffuse'], 'D med': med(D), 'D0 pc': efold(D, 30),
         'height pc': np.abs(o[:, 5] - med(o[:, 5])).mean() if len(o) else np.nan, '>1e37': int((L > 1e37).sum())}
    if len(o) > 20:
        n = np.sqrt(3 * L / HA / (4 * np.pi * 2.59e-13 * (o[:, 3] * 3.0857e18) ** 3)); k = D > 6
        q['n~D^'] = np.polyfit(np.log(D[k]), np.log(n[k]), 1)[0]; q['L~D^'] = np.polyfit(np.log(D[k]), np.log(L[k]), 1)[0]
        q['top 18'] = np.sort(L)[-18:].sum() / L.sum()
    return q
def spread(rows, k):
    x = np.array([r.get(k, np.nan) for r in rows], float); x = x[np.isfinite(x)]
    if not len(x): return '-'
    f = (lambda v: f'{v:.0f}') if k in ('number', 'D med', 'D0 pc', '>1e37', 'height pc') else (lambda v: f'{v:.2f}')
    return f(x[0]) if x.max() - x.min() < 1e-9 else f'{f(x.min())}-{f(x.max())}'
def shells(g):
    """Optical remnants a survey lists: H-alpha above 4 rayleighs on the mean (about 2e-17 erg/s/cm2/arcsec2, P), or young."""
    s = np.array([x[:9] if not isinstance(x[8], str) else x[:8] + [0] for x in g['shells']], float)
    if not len(s): return s
    s = s[s[:, 3] < 3]
    s = s[np.isin(s[:, 3], (0, 1, 2))]; sb = s[:, 5] / (4 * np.pi ** 2 * (s[:, 4] * 3.0857e18) ** 2) / 2.41e-7
    return s[(sb > 4) | (s[:, 7] < 5)]
if __name__ == '__main__':
    d = sys.argv[2]; old, new = load(d, 'before-first'), load(d, 'after')
    for g in new:
        A, C = ([row(g, x) for x in t.get(g, [])] for t in (old, new)); print(f'\n== {g}')
        for k in ('number', '>1e37', 'slope', 'log L max', 'diffuse', 'D med', 'D0 pc', 'n~D^', 'L~D^', 'height pc', 'top 18'):
            print(f"{k:10s} obs {OBS.get((g, k), '-'):34s} first {spread(A, k):13s} now {spread(C, k)}")
        for t, tag in ((old, 'first'), (new, 'now')):
            if g not in t: continue
            x = t[g]; s = [shells(i) for i in x]
            print(f"  {tag:8s} remnants {[len(i) for i in s]} D med {[round(2 * med(i[:, 4])) if len(i) else 0 for i in s]} cc {np.mean([i['cc'] for i in x]):.2f} ia {np.mean([i['ia'] for i in x]):.2f} wr {[i.get('wr') for i in x]} rings {[i['wind'] for i in x]} pn {x[0]['pn']}", end='')
            if True:
                c = np.array(x[0]['clouds'], float); h = np.array(x[0]['holes'], float)
                if len(c): b = c[c[:, 2] > 3e4]; print(f" | clouds {len(c)} >3e4 {len(b)} idle {1 - b[:, 4].mean():.2f} med {med(c[:, 2]):.0f} reflect {int(c[:, 5].sum())} | holes>50 {int((h[:, 2] > 50).sum())} >100 {int((h[:, 2] > 100).sum())} >360 {int((h[:, 2] > 360).sum())}", end='')
            print()
