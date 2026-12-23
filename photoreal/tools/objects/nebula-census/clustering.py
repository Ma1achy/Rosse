"""How births gather: pair counts of our regions against published ones. python clustering.py DIR [OUT.png]   (DIR as for compare.py)
Correlation dimension D: pairs closer than r grow as r^D; 2 is an even sheet. Projected and deprojected as the papers did (ours is face-on)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.spatial import cKDTree
from compare import load, seen, SURVEY
# D below the turn: young stars, Odekon 2008 (exponents -0.2, -0.4, -0.6, -1.0); M33's 617 bright regions, Sanchez+2010: 1.48 +- 0.08 below 500 pc, 2.01 +- 0.03 above 1 kpc; LMC young stars 1.50-1.61 (VMC 2022).
STARS = dict(smc=1.8, lmc=1.6, m33=1.4, m31=1.0); REGIONS = dict(m33=(1.48, .08, 2.01, .03))
def xy(g, n=None, name=''):
    o = seen(g, *SURVEY.get(name, (5, 1e35))[:2]); o = o[np.argsort(-o[:, 2])][:n]; return o[:, :2], o
def pairs(x, s): return cKDTree(x).count_neighbors(cKDTree(x), s).astype(float) - len(x)
def dim(x, a, b):
    s = np.geomspace(a, b, 9); n = pairs(x, s); k = n > 0; return np.polyfit(np.log(s[k]), np.log(n[k]), 1)[0] if k.sum() > 3 else np.nan
def excess(x, s, tries=6):
    """Pairs over those of points with the same radii and random angles."""
    rng = np.random.default_rng(1); r = np.hypot(*x.T); rr = 0
    for _ in range(tries): p = rng.uniform(0, 2 * np.pi, len(r)); rr = rr + np.diff(pairs(np.c_[r * np.cos(p), r * np.sin(p)], s))
    dd = np.diff(pairs(x, s)); return np.where((dd > 4) & (rr / tries > 2), dd / np.maximum(rr / tries, 1e-9), np.nan)
def ages(x, t, s):
    """Mean difference of age (Myr) of pairs by separation."""
    out = []; tree = cKDTree(x); p = tree.query_pairs(s[-1], output_type='ndarray'); d = np.hypot(*(x[p[:, 0]] - x[p[:, 1]]).T); dt = np.abs(t[p[:, 0]] - t[p[:, 1]])
    for a, b in zip(s[:-1], s[1:]): k = (d >= a) & (d < b); out.append(dt[k].mean() if k.sum() > 20 else np.nan)
    return np.array(out)
if __name__ == '__main__':
    d = sys.argv[1]; sets = {'first': load(d, 'before-first'), 'now': load(d, 'after')}
    for g in ('smc', 'lmc', 'm33', 'm31', 'grand_spiral'):
        for t, D in sets.items():
            n = 617 if g != 'smc' else 200; small, large, w = [], [], []
            for q in D[g]:
                x, _ = xy(q, n, g); small.append(dim(x, 60, 500)); large.append(dim(x, 1000, 3000)); w.append(excess(x, np.array([20, 60, 180, 540, 1600.]), 4))
            print(f'{g:13s}{t:6s} D(60-500 pc) {np.mean(small):.2f} [{min(small):.2f}-{max(small):.2f}]  stars seen {STARS.get(g, "-")} regions seen {REGIONS.get(g, ("-",))[0]}   D(1-3 kpc) {np.mean(large):.2f}   pairs over chance at 35, 100, 310, 930 pc', np.round(np.nanmean(w, 0), 1))
