import sys, json, numpy as np
from run import run
sys.path.insert(0, '../stars-look')
k = sys.argv[1]; r = json.load(open('data/%s.json' % k)); c = r['cam']; t = np.load('.cache/in/%s.npz' % k)['truth'] / r['white']
full = dict(discs=[k], jet=False, shells=[], flow='.cache/in/flow', cols=1024, flowRows=2048); half = dict(discs=[k], jet=False, shells=[])
lay = [dict(kind='layer')]
for name, mk, sets in (('full maps', full, [dict(step=.25), dict(step=1)]), ('half maps', half, [dict(step=1)])):
    o = run([dict(cam=c, objects=lay, set=s) for s in sets], mk)
    for s, a in zip(sets, o):
        L = a['light'] @ [.2126, .7152, .0722]; Q = t @ [.2126, .7152, .0722]; m = Q > Q.max() * 1e-4; cov = a['reads'] > 0; e = (L - Q)[m]
        print(name, s, 'light ratio %.4f' % (L.sum() / Q.sum()), 'rms/mean %.4f' % (np.sqrt((e**2).mean()) / Q[m].mean()), 'median rel %.4f' % np.median(np.abs(e) / Q[m]), 'reads %.1f max %d places %.1f' % (a['reads'][m].mean(), a['reads'].max(), a['places'][m].mean()), 'covered', cov.mean(), m.mean(), 'ms', a['ms'])
        np.save('.cache/%s_%s_%g.npy' % (k, name[:4], s['step']), a['light'])
