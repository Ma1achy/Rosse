"""Reads and places a covered ray, for every kind at four sizes and three settings. Counts, never times. Keeps .cache/count.json."""
import json, sys, numpy as np
from run import run
from same_light import KIND, view
SET = dict(reference=dict(step=.5), default=dict(step=1.), cheap=dict(step=1.5, cut=.01)); out = []
for k in (sys.argv[1].split(',') if len(sys.argv) > 1 else KIND):
    o, mk, R, _ = KIND[k]; jobs = []; key = []
    for name, px in (('full view', 756), ('300 px', 150), ('30 px', 15), ('point', 1)):
        for s, q in SET.items(): c, a = view(R, px, int(min(1512, 2 * px + 16))); jobs.append(dict(cam=c, objects=[dict(o, total=[1, 1, 1], spread=.4 * R)], set=q)); key.append((name, s, px))
    for (name, s, px), a in zip(key, run(jobs, mk)):
        h = a['reads'] > 0; n = max(h.sum(), 1); out.append(dict(kind=k, size=name, set=s, reads=float(a['reads'][h].sum() / n), p99=float(np.percentile(a['reads'][h], 99)) if h.any() else 0, places=float(a['places'][h].sum() / n), covered=int(h.sum()))); print('count', out[-1])
json.dump(out, open('.cache/count_%s.json' % '_'.join(sys.argv[1:] or ['all']), 'w'))
