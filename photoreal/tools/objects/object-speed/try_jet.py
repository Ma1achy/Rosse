"""The brick march against jets-2's own marcher on the dense volume. python try_jet.py [views]"""
import json, os, sys, numpy as np
from run import run
sys.path.insert(0, '.cache/src/jets-2/photoreal/tools/objects/jets-2')
try: import march as M
except ImportError: M = None        # only the truth pictures need it
H = json.load(open('data/jet.json')); LINES = np.array([[1, .035, .16], [1, .09, .02], [.1, 1, .62]], np.float32); KAP = [.8, 1.03, 1.3]; Y = np.array([.2126, .7152, .0722]); W, HH = 1600, 900
VIEW = dict(whole=((60, -900, 260), (0, 0, 0), 40), lobe=((250, -210, 60), (215, 0, 0), 40), base=((40, -120, 50), (0, 0, 0), 45), small=((800, -6000, 2000), (0, 0, 0), 40), end=((520, -120, 40), (100, 0, 0), 45))
def cam(v, w=W, h=HH): e, at, fov = VIEW[v]; f = np.subtract(at, e).astype(float); f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); return dict(eye=[float(x) for x in e], f=f.tolist(), r=r.tolist(), u=np.cross(r, f).tolist(), pix=2 * np.tan(np.radians(fov / 2)) / w, w=w, h=h)
def truth(v, step=.35, spp=2, w=W, h=HH):
    p = '.cache/jet_%s_%d.npy' % (v, w)
    if os.path.exists(p): return np.load(p)
    V = np.load('.cache/in/jet.npy').astype(np.float32); rgb = V[..., :3] @ LINES + V[..., 3:6]; vol = np.concatenate([rgb, V[..., 6:]], -1); e, at, fov = VIEW[v]; mid = np.array(V.shape[2::-1]) / 2; im = M.render(vol, KAP, M.camera(np.array(e) + mid, np.array(at) + mid, [0, 0, 1], fov), w, h, spp, step, True); np.save(p, im[..., :4]); return im[..., :4]
def obj(**k): return dict(kind='bricks', colours=LINES.tolist(), kappa=KAP, **k)
MK = dict(discs=[], jet=True, shells=[])
if __name__ == '__main__':
    from cmp import side
    vs = sys.argv[1].split(',') if len(sys.argv) > 1 else ['whole', 'lobe']; S = [dict(step=float(x)) for x in (sys.argv[2] if len(sys.argv) > 2 else '1').split(',')]; o = run([dict(cam=cam(v), objects=[obj()], set=s) for v in vs for s in S], MK); q = 0
    for v in vs:
        t = truth(v); T = t[..., :3] @ Y; br = np.percentile(T, 99.5)
        for s in S:
            a = o[q]; q += 1; L = a['light'] @ Y; m = T > .003 * br; hit = a['reads'] > 0; d = np.abs(L - T); print(v, s, 'light %.4f' % (L.sum() / T.sum()), 'median rel %.4f p90 %.4f' % tuple(np.percentile((d / T)[m], [50, 90])), 'rms/bright %.4f' % (np.sqrt((np.minimum(d, br)**2).mean()) / br), 'reads %.1f p99 %d places %.1f' % (a['reads'][hit].mean(), np.percentile(a['reads'][hit], 99), a['places'][hit].mean()), 'cover %.2f ms %d' % (hit.mean(), a['ms']))
            if s['step'] == 1: side(t[..., :3], a['light'], '.cache/j_%s.png' % v, (0, 900, 0, 1600), 3 / br, 2)
