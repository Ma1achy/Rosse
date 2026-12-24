"""The table sky against the spectral Monte Carlo truth (../planet-atmospheres/truth.py), same record, no refraction in either.
python3 check.py WORLD [planet-air options]: signed error in percent, with the truth's own noise."""
import subprocess, sys, os, time
import numpy as np
import air
from air import W, O, LAM
sys.path.insert(0, air.__file__.rsplit('/', 1)[0])
import truth
HERE = os.path.dirname(os.path.abspath(__file__)); BIN = HERE + '/target/release/planet-air'
def ray(el, az): e, a = np.radians(el), np.radians(az); return np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
VIEWS = [(90, 0), (40, 90), (20, 180), (15, 0), (3, 1), (3, 10), (3, 40), (3, 90), (3, 180), (8, 180)]
def probe(world, rows, opts=()):
    r = subprocess.run([BIN, 'probe', f'air={HERE}/out/{world}.air', *opts], input='\n'.join(' '.join(map(str, q)) for q in rows), capture_output=True, text=True); return np.array([[float(x) for x in l.split()] for l in r.stdout.splitlines()]), r.stderr.strip()
def reference(world, els, lams, spp=8000, views=VIEWS, h=2., noise=.012, budget=7.):
    """Truth with its noise driven down to about `noise` or until `budget` seconds a wavelength are spent; kept on disk per star height."""
    out = []
    for e in els:
        path = f'{HERE}/out/truth-{world}-{e:g}-{"_".join(map(str, lams))}-{h:g}-{len(views)}.npz'
        if not os.path.exists(path):
            w = air.RECORDS[world](); T = np.zeros((len(views), len(lams))); E = T.copy()
            for k, i in enumerate(lams):
                L = W.layers(w, LAM[i], 160); o = np.array([0, 0, L.r[0] + h]); d = np.array([ray(*v) for v in views]); a = v = n = 0; t0 = time.time()
                while time.time() - t0 < budget:
                    t, s = truth.radiance(w, LAM[i], o, d, ray(e, 0), spp, 1 + 1000 * n, L=L); a = a + t; v = v + s**2; n += 1
                    if np.median(np.sqrt(v) / np.maximum(a, 1e-300)) < noise: break
                T[:, k] = a / n; E[:, k] = np.sqrt(v) / n
            np.savez(path, T=T, e=E)
        z = np.load(path); out.append((z['T'], z['e']))
    return np.array([o[0] for o in out]), np.array([o[1] for o in out])
if __name__ == '__main__':
    world = sys.argv[1]; opts = [a for a in sys.argv[2:] if '=' in a and not a.startswith(('els', 'lams'))]; kv = dict(a.split('=') for a in sys.argv[2:]); els = [float(x) for x in kv.get('els', '40,5,0.5,-3,-6').split(',')]; lams = [int(x) for x in kv.get('lams', '3,8,13').split(',')]
    T, e = reference(world, els, lams); P, note = probe(world, [(2, *v, s) for s in els for v in VIEWS], ['bend=0', *opts]); P = P.reshape(len(els), len(VIEWS), -1)[..., lams]; print(note, '\nviews (el, az):', VIEWS)
    for j, s in enumerate(els):
        for k, i in enumerate(lams): print(f'star {s:5.1f} {LAM[i]:.3f} um ', ' '.join(f'{100 * (P[j, v, k] / T[j, v, k] - 1):+6.1f}' for v in range(len(VIEWS))), '  noise', ' '.join(f'{100 * e[j, v, k] / T[j, v, k]:.1f}' for v in range(len(VIEWS))))
