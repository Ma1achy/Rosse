"""The air of any place record, for the solver of ../planet-air. python3 airs.py record.json out.air"""
import os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'planet-air'))
import numpy as np, air as A, optics as O
from worlds import World, Particles
# kinds of haze: size um, spread, index, soaking up by wavelength
DUST = [[.38, .0085], [.45, .0055], [.55, .0028], [.65, .0015], [.72, .0012]]
MIE = dict(damp=(.32, .4, 1.38, .0004), dust=(1.4, .6, 1.53, DUST), fine=(.17, .35, 1.45, .004), clear=(.15, .3, 1.44, .003), salt=(1.1, .5, 1.5, .0004), ice=(3., .2, 1.31, 0.), red=(1.0, .5, 1.6, [[.38, .05], [.45, .035], [.55, .012], [.65, .003], [.72, .002]]),
           tar=(.22, .4, 1.6, [[.38, .06], [.46, .035], [.55, .016], [.70, .005]]), soot=(.12, .3, 1.7, [[.38, .10], [.55, .08], [.70, .07]]), sulphur=(.7, .4, 1.9, [[.38, .02], [.43, .006], [.48, .0008], [.55, .0001], [.72, .0001]]))
def record(name, s):
    a = s['air']; p, T = max(a['p'] * 1e5, .01), a['T']; mu = sum({'H2': 2, 'He': 4, 'CH4': 16, 'N2': 28, 'O2': 32, 'Ar': 40, 'CO2': 44, 'H2O': 18, 'SO2': 64}.get(k, 29) * v for k, v in a['mix'].items()) / sum(a['mix'].values())
    Hs = 8314.46 * T / mu / s['g']; P = [Particles(f'{k}{i}', tau, (lambda h: lambda z, q: np.exp(-z / h))(h), MIE[k]) for i, (k, tau, h) in enumerate(a['haze'])]
    prof = [[p, T], [p * .25, T * .78], [p * .05, T * .74], [p * .001, T * .8], [p * 1e-5, T * .7]]; g = a.get('ground', [.12, .14, .15])
    return World(name, s['R'], s['g'], p, a['mix'], prof, min(12 * Hs, 6e5), P, ozone_du=a.get('ozone', 0.), ground=[[.4, g[2]], [.55, g[1]], [.7, g[0]]])
if __name__ == '__main__':
    r = json.load(open(sys.argv[1])); A.export(record(r['id'], r['stage']), sys.argv[2])
