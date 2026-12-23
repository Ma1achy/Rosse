"""What a ray costs and what cheaper settings lose. Counts, never times. python3 cost.py
Reads: one filtered read of a block or detail tile = 1; light at a step = 3 (beam, later light, direction; four bands in one texel each)."""
import numpy as np
import scene as SC, stills as ST, bricks as B
SETS = dict(reference=dict(q=.5, save=0., done=.002), full=dict(q=1., save=.03, done=.006), default=dict(q=1.5, save=.06, done=.015), cheap=dict(q=2.2, save=.15, done=.03))
def block(X, n=4): H, W = X.shape[:2]; return X[:H // n * n, :W // n * n].reshape(H // n, n, W // n, n, 3).mean((1, 3))
def table(s, views, W=480, H=270):
    for name, cam in views:
        kw = dict(yaw=cam[3], pitch=cam[4], fov=cam[5]); ref = None
        for k, o in SETS.items():
            A = s.raw(W, H, *cam[:3], **kw, spp=3 if k == 'reference' else 1, **o); c = s.count / s.count[0]; X = s.light(A)
            if ref is None: e = SC.meter(X, .25); ref = block(SC.develop(X, e))
            d = block(SC.develop(X, e)) - ref; reads = c[3] + 3 * (c[1] + c[4] / 4); print(f'{name:16s} {k:10s} steps {c[1]:5.0f} in cloud {c[2]:4.0f} shadow points {c[4]:4.0f} reads {reads:5.0f}  error {100 * np.sqrt((d**2).mean()):.2f} % bias {100 * d.mean():+.2f} %', flush=True)
        for px in (24., 36.): r = B.count(s, *cam, px=px, c0=.2, levels=9); print(f'    bricks at {px:.0f} pixels a voxel: {sum(q[2] for q in r)}', flush=True)
if __name__ == '__main__':
    s = SC.Scene('jupiter', -92.587, -17.498, (34, 165)); table(s, [('orbit 330 km', (0, -420, 330, 25, -20, 62)), ('above the tops', (70, 70, 34, 280, -8, 60)), ('between decks', (60, 40, 2, 298, 6, 70)), ('under water cloud', (40, 0, -66, 300, 18, 80))])
