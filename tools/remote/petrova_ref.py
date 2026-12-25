"""Runs in the old program's folder: writes the star's field, the strands and the line's light of the flight (clips.py fly) as plain numbers."""
import json, os, sys, time
sys.path.insert(0, os.getcwd()); out = sys.argv[1]
from scene_arc import *
import numpy as np
print('numpy', np.__version__)
N = 288; t0 = time.time(); L, r, A = setup(n=1500); P = A.now; W = A.sets[0][0]; mean = np.median(W, 0); k = np.linspace(0, 1, 520); sw = -unit(P); across = unit(np.cross([0, 0, 1.], P)); f = np.where(k < .5, .5 * (2 * k)**3, 1 - .5 * (2 - 2 * k)**3)
def path(s):
    g = np.interp(s, [0, .12, .5, .88, 1], [.02, .06, .5, .972, .9985]); q = np.array([np.interp(g, f, mean[:, c]) for c in range(3)]); far = np.interp(s, [0, .10, .5, .9, 1], [5.2, 3.4, 7.5, 1.2, .10]); return q + (across * .55 + np.array([0, 0, .8])) * far
S = [float(np.interp(i / (N - 1), [0, .30, .42, .66, 1], [0, .11, .22, .80, 1])) for i in range(N)]; ker = np.hanning(25); ker /= ker.sum(); S = np.clip(np.convolve(np.pad(S, 12, 'reflect', reflect_type='odd'), ker, 'valid'), 0, 1)
def camera(i, w):
    e = path(S[i]); d0 = unit(np.array([0, 0, .5]) - e); d1 = unit(P - e); m = float((lambda x: x * x * (3 - 2 * x))(np.clip((i / (N - 1) - .03) / .40, 0, 1))); an = np.arccos(np.clip(d0 @ d1, -1, 1)); return Camera(e, target=e + (np.sin((1 - m) * an) * d0 + np.sin(m * an) * d1) / np.sin(an), fov=44, w=w, h=w * 9 // 16, ss=1)
c = L.c
star = dict(seed=int(c.seed), rss=float(c.rss), mm=float(c.mm), t=float(c.t), m=[float(x) for x in c.m], poles=np.column_stack([L.pos, L.q]).astype(float).round(9).tolist(), twists=np.asarray(L.tw, float).round(8).tolist(), teff=float(L.star.teff), radius=float(L.star.radius))
json.dump(dict(star=star, record=r, planet=P.tolist(), d=A.d, Rp=A.Rp, w=A.w, T=A.T, R=A.R, star26=float(STAR26)), open(out + '/petrova-star.json', 'w'))
json.dump([dict(i=i, eye=q.eye.tolist(), f=q.f.tolist(), r=q.r.tolist(), u=q.u.tolist()) for i in range(N) for q in [camera(i, 1280)]], open(out + '/petrova-cameras.json', 'w'))
keep = {}
for n, (W, wide, dens, face, watt) in enumerate(A.sets):
    wide = np.broadcast_to(wide, dens.shape); watt = np.broadcast_to(watt, dens.shape); pick = np.arange(0, len(W), 50); keep.update({f'W{n}': W[pick], f'wide{n}': wide[pick], f'dens{n}': dens[pick], f'face{n}': face[pick], f'watt{n}': watt[pick]})
    print('set', n, W.shape, 'sums', W.sum((0, 1)), wide.sum(), dens.sum(), watt.sum())
np.savez_compressed(out + '/petrova-strands.npz', **{k: v.astype(np.float64) for k, v in keep.items()})
fr = {}
for i in (4, 60, 148, 190, 250):
    cam = camera(i, 640); g = A.draw(cam); gl, on = globe(cam, P, A.Rp, sw); hide = on & (np.linalg.norm(P - cam.eye) < np.linalg.norm(P)); g[hide] = 0; o = heat(L, cam, np.full((cam.h, cam.w), 1 - r['cover'])); x = g[..., 0] / STAR26; ev = .55 / max(np.quantile(x[~on], .985) if (~on).any() else 1, .25); hot = np.where(on, gl, o); im = D.film(D.glare((hot[..., None] / STAR26 * .35 + stars(cam)[..., None]) * HEAT + x[..., None] * ev * LINE, cam.deg, .8))
    fr[f'line{i}'] = x.astype(np.float32); fr[f'deep{i}'] = g[..., 1].astype(np.float32); fr[f'hot{i}'] = (hot / STAR26).astype(np.float32); fr[f'ev{i}'] = np.float64(ev); fr[f'film{i}'] = (im.clip(0, 1) * 255 + .5).astype(np.uint8); print('frame', i, 'ev', ev, 'most', x.max(), 'sum', x.sum(), time.time() - t0, flush=True)
np.savez_compressed(out + '/petrova-frames.npz', **fr)
