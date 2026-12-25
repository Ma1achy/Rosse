import sys, os, resource; sys.path.insert(0, os.getcwd())
import numpy as np
import yso
from march import flat, render
import develop as D
# From which solves the middle picture of the young star was drawn: its three line channels, without the cloud widened round it (views.py young, frac .92), so that it stays small.
d, s = sys.argv[1:3]; z = np.load(f'{d}/old/youngstar_middle.npz'); a = z['im'][..., :3].astype(np.float32) * np.float32(z['scale']); g = lambda m: m.reshape(90, 10, 160, 10).mean((1, 3))
for p in ('near0 near1', 'near1 near0', 'far0 far1', 'far1 far0'):
    J = yso.two_sides(*[yso.load(f'{s}/{k}.npz') for k in p.split()]); v = yso.volume(J); del J; nz, ny, nx = v.shape[:3]; t, r = np.radians(15), np.radians(14)
    cam, half = flat([nx / 2, ny / 2, nz / 2], [np.sin(t), np.cos(t), 0], [np.sin(r), 0, np.cos(r)], nx * .92); im = render(v, D.EXT, cam, 1600, 900, 1, 1., True, half)[..., :3]; del v
    print(p, 'cells', (nz, ny, nx), 'sum new/old', (im.sum((0, 1), dtype=np.float64) / a.sum((0, 1), dtype=np.float64)).round(3), 'correlation at 10 pixels', [np.corrcoef(g(a[..., k]).ravel(), g(im[..., k]).ravel())[0, 1].round(4) for k in range(3)], 'peak GB', round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2), flush=True)
