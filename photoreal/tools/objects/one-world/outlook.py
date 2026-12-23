"""outlook.py GAL DIR: from the dust seen looking out of each nebula, the places (1..n) that see it best: low dust, 350 to 900 pc off, near the plane."""
import glob, json, sys
import numpy as np
R = {r['i']: r for r in json.load(open(sys.argv[1] + '/regions.json'))}; pc = 4727.272727; kn = np.exp(np.linspace(np.log(1), np.log(30000), 20)); out = []
F = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))]
for f in glob.glob(sys.argv[2] + '/o_*.tau.f32'):
    i, k = map(int, f.split('/o_')[-1].split('.')[0].split('_')); r = R[i]; t = np.fromfile(f, 'f4').reshape(64, 64, 20); fw = F[k]; rt = np.cross(fw, [0, 0, 1]); c = np.array(r['centre']) * pc
    for y in range(64):
        for x in range(64):
            d = fw + rt * ((x + .5 - 32) / 32) - np.array([0, 0, 1.]) * ((y + .5 - 32) / 32); d /= np.linalg.norm(d)
            for D in (450, 700, 1000):
                z = c[2] + d[2] * D
                if abs(z) > 130: continue
                tau = np.interp(np.log(D), np.log(kn), t[y, x]); s = r['q49'] / r['radius'] ** 2 * np.exp(-.9 * tau); out.append((s, i, tau, D, *(c + d * D)))
out.sort(key=lambda q: -q[0]); n = {}
for q in out:
    n[q[1]] = n.get(q[1], 0) + 1
    if n[q[1]] in (1, 60): r = R[q[1]]; print('score %.3f region %d tau %.2f D %d at %.1f %.1f %.1f | q %.0f age %.2f r %.1f' % (*q, r['q49'], r['age'], r['radius']))
    if sum(v >= 60 for v in n.values()) >= 8: break
