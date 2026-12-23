"""Solve one scene and keep a snapshot: python3 run.py KIND SEED N OUT [key=value ...]. Prints progress."""
import os, sys, time
import numpy as np
import scenes
from flow import *


def go(kind, seed, n, out, limit=3600, frames=0, stop=None, **kw):
    s = getattr(scenes, kind)(n=n, seed=seed, **kw); t0 = t1 = time.time(); fr = []
    while not s.done(stop) and time.time() - t0 < limit:
        s.step()
        if time.time() - t1 > 30: t1 = time.time(); print(kind, seed, 'steps', s.f.n, 't %.1f' % s.f.t, 'reach %.2f' % s.head(), 'wall %.0f' % (t1 - t0), flush=True)
    d = s.keep(); d.update(t=s.f.t, wall=time.time() - t0, steps=s.f.n, dx=s.f.dx); np.savez(out, **{k: (v.astype(np.float16) if getattr(v, 'ndim', 0) >= 3 and v.dtype == np.float32 and np.abs(v).max() < 6e4 else v) for k, v in d.items()}); print('done', kind, seed, 'steps', s.f.n, 'wall %.0f' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    a = sys.argv; go(a[1], int(a[2]), int(a[3]), a[4], **{k: float(v) if '.' in v or 'e' in v else int(v) for k, v in (x.split('=') for x in a[5:])})
