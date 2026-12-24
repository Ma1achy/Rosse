"""Python reader of export.ts. load(path, n) -> array [row, column, (east, north, up, ustar, 1/L, pool)]; make(...) runs the exporter."""
import os, subprocess, tempfile, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
def load(path, n, globe=True): return np.fromfile(path, '<f4').reshape(n // 2 if globe else n, n, 6)
def make(body='earth', seed=7, n=512, t=0., patch=None, z=10.):
    """patch: (lon, lat, half size in m) for a page with gusts, else the whole globe without them."""
    p = tempfile.mktemp('.f32'); a = ['node', os.path.join(HERE, 'export.ts'), 'patch' if patch else 'globe', body, str(seed), str(n), str(t), p] + ([str(x) for x in patch] + [str(z)] if patch else [])
    subprocess.run(a, check=True); r = load(p, n, not patch); os.remove(p); return r
