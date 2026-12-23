"""Phase functions of cloud drops and ice at planet-air's 16 wavelengths, on its angle grid: python3 grains.py OUT. Same particles as planet-clouds (export_air.py, `grain`)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'planet-air'))
import numpy as np, air as A, optics as O
n = lambda P: P / (-np.trapezoid(P, O.MU) / 2)
ice = n(.55 * O.hg(O.MU, .86) + .40 * O.hg(O.MU, .55) + .05 * O.hg(O.MU, -.3))
drop = np.stack([np.interp(A.THETA, O.THETA, n(O.mie(l, 10., .1, 1.333, 0.)[3])) for l in A.LAM], 1); crystal = np.repeat(np.interp(A.THETA, O.THETA, ice)[:, None], A.NL, 1)
np.concatenate([drop, crystal]).astype('<f4').tofile(sys.argv[1])
