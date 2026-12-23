"""Takes named pictures and keeps the linear light. python shots.py OUT name[,name] width [key=value ...]"""
import json, os, sys, time
import numpy as np
from PIL import Image
import link, model as M, march as X, sky as K, develop as V

# thin glowing gas: temperature by radius only, depth about 0.1 to 3, no shadows
HERO = dict(a=0., rout=26., sig_t=.02, sig=(1.0, 1.35), slope=.40, irr=0., deta=.02, tear=.6, soft=.8, rim=.9, ridge=.45, haze=3e-3, seed=5, cells=22, life=.9, born=2.6, warp=.3, tall=1.2, h=.045, skin=(.35, .5), tau=.9, m=4.5e10, lam=.0012, flare=0., hump=.12)
DEEP = dict(h=.1, m=6.6e10, lam=.006, a=.7, rout=66., slope=.33, sig=(.12, 1.25), sig_t=.62, life=.6, born=1.6, tau=700., skin=(.1, .42), flare=0., hump=.12, tall=1.8, cells=10, ridge=.6, seed=1, tear=.27)      # an opaque one, lit from its centre
# azimuth 90 unless given
VIEWS = dict(thin=dict(dist=75, inc=62, fov=44), arc=dict(dist=60, inc=84, fov=36), arc2=dict(dist=60, inc=78, fov=30), ring=dict(dist=60, inc=80, fov=26), under=dict(dist=190, inc=88.6, fov=13), hero=dict(dist=150, inc=74, fov=46), low=dict(dist=95, inc=78, fov=60), mid=dict(dist=130, inc=60, fov=50), face=dict(dist=225, inc=12, fov=50), edge=dict(dist=190, inc=88.5, fov=48),
             near=dict(dist=24, inc=68, fov=74), far=dict(dist=500, inc=70, fov=36))
_stars = None


def take(out, name, view, disc=None, w=480, h=None, ss=1, strips=1, stars=True, scene=None, shoot={}, **sc):
    global _stars
    h = h or int(w * 9 / 16); t0 = time.time(); s = scene or X.Scene(M.Disc(**{**HERO, **(disc or {})}), **sc); t1 = time.time(); v = dict(view); eye = X.orbit_eye(v.pop('dist'), v.pop('inc'), v.pop('az', 90.)); parts = []
    for k in range(strips): parts.append(s.shoot(eye, w=w, h=h, ss=ss, rows=(h * k // strips, h * (k + 1) // strips), **v, **shoot)); cam = parts[-1][0]
    im, tr, D, rec, cn = (np.concatenate([p[1][i] for p in parts]) for i in range(5)); sk = None
    if stars: _stars = _stars or K.Stars(); sk = K.sky(D, tr, cam[2], _stars)
    np.savez(f'{out}/{name}.npz', im=im.astype(np.float32), sky=sk if sk is not None else np.zeros(1), tr=tr.astype(np.float16), rec=rec.astype(np.float32))
    print(name, f'scene {t1 - t0:.1f}s, picture {time.time() - t1:.1f}s, gas samples a ray {cn[:, 0].sum() / (w * h * ss * ss):.0f}, knots {cn[:, 1].sum() / (w * h * ss * ss):.0f}, luminance 50/99/max', np.percentile(im @ V.LUMA, [50, 99, 100]).round(1), flush=True)
    return im, sk, rec, s


def dev(out, name, tag='', **k):
    z = np.load(f'{out}/{name}.npz'); b, e = V.develop(z['im'], z['sky'] if z['sky'].ndim == 3 else None, **k); Image.fromarray(b).save(f'{out}/{name}{tag}.png'); return b


def grid(out, name, ims, cols=2):
    h = max(i.shape[0] for i in ims); w = max(i.shape[1] for i in ims); r = -(-len(ims) // cols); o = np.zeros((r * h, cols * w, 3), np.uint8)
    for k, i in enumerate(ims): o[k // cols * h:k // cols * h + i.shape[0], k % cols * w:k % cols * w + i.shape[1]] = i
    Image.fromarray(o).save(f'{out}/{name}.png')
