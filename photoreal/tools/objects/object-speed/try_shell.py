"""The sheet march against small even steps (shell_ref.cpp). python try_shell.py VIEWS STEPS [shell]"""
import ctypes as ct, json, os, sys, numpy as np
from run import run
Y = np.array([.2126, .7152, .0722]); SH = json.load(open('data/shell.json')); HA, O3 = np.array([1, .09, .12]), np.array([.10, 1, .62])
def cam(dist, w, h, R, d=(.55, -.75, .35), fov=40): f = -np.array(d) / np.linalg.norm(d); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); pix = 2 * np.tan(np.radians(fov / 2)) / w; return dict(eye=(-f * dist * R).tolist(), f=f.tolist(), r=r.tolist(), u=np.cross(r, f).tolist(), pix=pix, w=w, h=h)
VIEW = dict(full=(3.6, 1600, 900), mid=(3.6, 400, 300), small=(3.6, 60, 60), near=(1.9, 1600, 900))
def truth(k, v, ss=2):
    p = '.cache/shell%d_%s.npy' % (k, v)
    if os.path.exists(p): return np.load(p)
    s = SH[k]; m = np.fromfile('data/' + s['file'] if os.path.exists('data/' + s['file']) else '.cache/' + s['file'], np.float16).reshape(s['height'], s['width'], 4).astype(np.float32); c = cam(*VIEW[v], s['most']); o = np.zeros((c['h'], c['w'], 2), np.float32); P = lambda a: np.ascontiguousarray(a, np.float32).ctypes.data_as(ct.c_void_p); F = ct.c_float; q = [np.ascontiguousarray(c[x], np.float32) for x in ('eye', 'f', 'r', 'u')]
    ct.CDLL('.cache/shell_ref.so').shell(P(m), s['width'], s['n'], *[P(x) for x in q], F(c['pix']), c['w'], c['h'], ss, F(s['mean']), F(s['least']), F(s['most']), F(.002), o.ctypes.data_as(ct.c_void_p)); np.save(p, o); return o
def colours(s): t = sum(s['light']); return [(HA * s['light'][0] / t).tolist(), (O3 * s['light'][1] / t).tolist()]
def obj(k=0, i=0, **a): return dict(kind='sheet', i=i, colours=colours(SH[k]), **a)
if __name__ == '__main__':
    from cmp import side
    k = int(sys.argv[3]) if len(sys.argv) > 3 else 0; f = SH[k]['file']; vs = sys.argv[1].split(','); st = [float(x) for x in sys.argv[2].split(',')]; o = run([dict(cam=cam(*VIEW[v], SH[k]['most']), objects=[obj(k)], set=dict(step=x)) for v in vs for x in st], dict(discs=[], jet=False, shells=[('data/' if os.path.exists('data/' + f) else '.cache/') + f])); q = 0
    for v in vs:
        t = truth(k, v) @ np.array(colours(SH[k])); T = t @ Y; br = np.percentile(T, 99); c = cam(*VIEW[v], SH[k]['most'])
        for x in st:
            a = o[q]; q += 1; L = a['light'] @ Y; m = T > .01 * br; d = np.abs(L - T); hit = a['reads'] > 0; print(k, v, x, 'light %.4f' % (L.sum() / T.sum()), 'median rel %.4f p90 %.4f' % tuple(np.percentile((d / np.maximum(T, 1e-30))[m], [50, 90])), 'reads %.1f p99 %d max %d places %.1f' % (a['reads'][hit].mean(), np.percentile(a['reads'][hit], 99), a['reads'].max(), a['places'][hit].mean()), 'ms', a['ms'], 'whole %.4f' % (L.sum() * (c['pix'] * np.linalg.norm(c['eye']))**2 / (sum(np.array(z) @ Y for z in colours(SH[k])))))
            if x == st[0]: side(t, a['light'], '.cache/s_%d_%s.png' % (k, v), (0, c['h'], 0, c['w']), 2 / br, 2)
