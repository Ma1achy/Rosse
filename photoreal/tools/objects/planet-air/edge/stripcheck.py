"""Errors between two pictures of light where it is at least a ten-thousandth of the brightest. python3 stripcheck.py A.lin B.lin"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import numpy as np, develop as D
f, g = (D.load(p)[..., :3] @ D.Y for p in sys.argv[1:3]); m = f > f.max() * 1e-4; e = g[m] / f[m] - 1; print('rms %.2f %%, 99 in 100 under %.1f %%, most %.1f %%' % (100 * np.sqrt((e**2).mean()), 100 * np.percentile(abs(e), 99), 100 * abs(e).max()))
