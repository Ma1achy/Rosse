"""Error against cost: many settings of the solver against the same cached truth. python3 sweep.py WORLD 'opt opt' 'opt opt' ..."""
import sys, numpy as np
from check import *
world = sys.argv[1]; els = [40., 5., .5, -3.]; T, e = reference(world, els, [3, 8, 13]); near = np.array([v in ((3, 1), (3, 10)) for v in VIEWS])
for o in sys.argv[2:]:
    P, note = probe(world, [(2, *v, s) for s in els for v in VIEWS], ['bend=0', *o.split()]); P = P.reshape(len(els), len(VIEWS), -1)[..., [3, 8, 13]]; r = P / T - 1; w = 1 / (e / T + .01)**2; f = lambda r, w: f'{100 * (r * w).sum() / w.sum():+5.1f} {100 * np.sqrt((r * r * w).sum() / w.sum()):5.1f}'
    print(f'{o:44s}', note, '| far: mean, rms', ' '.join(f(r[j][~near], w[j][~near]) for j in range(4)), '| near', ' '.join(f(r[j][near], w[j][near]) for j in range(4)), flush=True)
