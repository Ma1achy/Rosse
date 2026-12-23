"""What the live renderer would draw: python3 live.py      Counts, never timings.
The same pieces as swarm.py, sorted by size on a 3024 x 1890 screen: near ones as meshes in steps of detail, small ones as points holding a ball, the rest as the sheet."""
import numpy as np, swarm as W, swarmviews as V
W0, H0 = 3024, 1890
STEPS = ((60, 1e9, 1280, 'mesh 1280'), (22, 60, 320, 'mesh 320'), (8, 22, 80, 'mesh 80'), (.8, 8, 0, 'point, lit ball'), (0, .8, 0, 'point, one pixel'))      # radius in pixels from, to; triangles. Relief finer than the mesh comes from the shader
def count(ring, alt, heading, pitch, fov=60., fade=(.5, 1.3), tau=None, cap=2.4):
    k = W.KIND[ring]; tau = tau or dict(A=.459, B=5.7, C=.0833)[ring]; r = V.AT[ring]; om, ka, nu = W.rates('saturn', r, 60268e3); K = W.pack(k, min(tau, cap), om, ka, nu, 1, 7, W.eta(ring)); c = W.look((0, 0, alt), heading, pitch, fov); t = np.tan(np.radians(fov / 2)); pix = 2 * t / W0
    b = W.pieces(K, W.want(c['eye'], c['F'][:2] / np.hypot(*c['F'][:2]), min(np.radians(fov / 2) / max(np.cos(np.radians(abs(pitch) + 18)), .2) + .05, np.pi), 60., pix, 1.2e4, fade), 0., 0); p = b['p'] - [0, 0, alt]; z = p @ c['F']; x, y = p @ c['R'], p @ c['U']; vis = (z > 0) & (abs(x) < z * t + b['r'] * 1.3) & (abs(y) < z * t * H0 / W0 + b['r'] * 1.3); d = np.linalg.norm(p, axis=1); px = b['r'] / (d * pix); o = []
    for lo, hi, tri, n in STEPS: q = vis & (px >= lo) & (px < hi); o.append((n, int(q.sum()), int(q.sum()) * tri, float((np.pi * np.minimum(px[q], 2000)**2 * K[15]).sum()) / (W0 * H0)))
    return len(b), int(vis.sum()), o
if __name__ == '__main__':
    for n, a in {'A, 13 m': ('A', 13, 165, -9), 'A, 100 m': ('A', 100, 158, -24), 'A, 1 km': ('A', 1000, 150, -42), 'A, 10 km': ('A', 1e4, 150, -52), 'B, 14 m': ('B', 14, 165, -9), 'B, 100 m': ('B', 100, 158, -24), 'C, 60 m': ('C', 60, 165, -20)}.items():
        m, v, o = count(*a); print(f'{n:9s} made {m / 1e3:6.0f}k  in view {v / 1e3:6.0f}k  triangles {sum(x[2] for x in o) / 1e6:5.2f} M  ' + '  '.join(f'{x[0]}: {x[1] / 1e3:.1f}k' for x in o) + f'  layers over the screen {sum(x[3] for x in o):.2f}', flush=True)
