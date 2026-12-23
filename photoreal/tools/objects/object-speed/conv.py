"""How the disc's error falls with the step: against our own finest step, and against compact-look-2's marcher."""
import json, sys, numpy as np
from run import run
k = sys.argv[1]; r = json.load(open('data/%s.json' % k)); c = r['cam']; t = np.load('.cache/in/%s.npz' % k)['truth'] / r['white']; Y = [.2126, .7152, .0722]
S = [.1, .5, .75, 1, 1.4]; o = run([dict(cam=c, objects=[dict(kind='layer')], set=dict(step=s, cut=.0005 if s < .3 else .004)) for s in S], dict(discs=[k], jet=False, shells=[], flow='.cache/in/flow', cols=1024, flowRows=2048))
Q = t @ Y; F = o[0]['light'] @ Y; m = Q > Q.max() * 1e-4
box = lambda a: a[:900, :1600].reshape(225, 4, 400, 4).mean((1, 3))
for s, a in zip(S, o):
    L = a['light'] @ Y; f = lambda R: 'ratio %.4f median %.4f blurred4 %.4f' % (L.sum() / R.sum(), np.nanmedian(np.abs(L - R)[m] / np.maximum(R[m], 1e-9)), np.median((np.abs(box(L) - box(R)) / np.maximum(box(R), 1e-9))[box(R) > R.max() * 1e-4])); print(k, s, '| to finest', f(F), '| to reference', f(Q), '| reads %.1f p99 %d places %.1f ms %d' % (a['reads'][m].mean(), np.percentile(a['reads'][m], 99), a['places'][m].mean(), a['ms']))
np.save('.cache/%s_fine.npy' % k, o[0]['light']); np.save('.cache/%s_1.npy' % k, o[3]['light'])
