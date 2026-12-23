"""Does the ring keep its light between sheet, fog and boulders? One straight-down view at rising heights: mean brightness of each way of drawing it."""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import flight as F, closeup as C, scene as S, views as VW, ringmodel as RM
M, TB = VW.planet('saturn'); s = RM.saturn()
for alt in (100., 400., 1500., 6000., 30000.):
    kw = dict(w=240, h=136, ss=2, fov=40, gain=VW.GAIN['saturn']); a, _, _ = C.shot(s, M, TB, F.PLACE, 40., alt, 150., -62., F.SUN, near=1e8, far=2e8, **kw); b, _, _ = C.shot(s, M, TB, F.PLACE, 40., alt, 150., -62., F.SUN, near=1e-3, far=2e-3, **kw)
    print(f'{alt:7.0f} m   drawn {a[..., 1].mean():.4f}   sheet {b[..., 1].mean():.4f}   ratio {a[..., 1].mean() / b[..., 1].mean():.3f}', flush=True)
