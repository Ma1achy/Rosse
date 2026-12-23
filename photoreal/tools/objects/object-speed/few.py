"""Fewer rays: error against rays, still and moving. python few.py disc|lit|hole|jet|shell [still|slow|fast|turn] ...
Truth is one ray a pixel of the same moment. For each way: `error`, rms over the bright level; `sharp`, strength of the finest detail over the truth's (below 1: soft, above: grain);
`crawl`, change from frame to frame that truth does not have, over the bright level; `ghost`, how much of the error looks like an older frame (0: none)."""
import json, sys
import numpy as np
from scipy.ndimage import gaussian_filter as G, map_coordinates
from run import run, HERE
import try_jet as J, try_shell as SH
Y = np.array([.2126, .7152, .0722]); W, H = 800, 450
n = lambda v: v / np.linalg.norm(v)


def look(eye, at, pix, w=W, h=H, up=(0, 0, 1.)): f = n(np.subtract(at, eye)); r = n(np.cross(f, up)); return dict(eye=[float(x) for x in eye], f=f.tolist(), r=r.tolist(), u=np.cross(r, f).tolist(), pix=float(pix), w=w, h=h)
def spin(v, a, k=(0, 0, 1.)): k = n(np.array(k, float)); v = np.array(v, float); return v * np.cos(a) + np.cross(k, v) * np.sin(a) + k * (k @ v) * (1 - np.cos(a))
def scene(k):
    if k in ('disc', 'lit', 'hole'): r = json.load(open(HERE + '/data/%s.json' % k)); c = r['cam']; e = np.array(c['eye']); P = r['P']; T = 2 * np.pi / (P['gm'] * P['rd']**-1.5); u = P['M'] if P['M'] > 0 and k == 'hole' else P['rd']; return dict(kind='layer'), dict(discs=[k], jet=False, shells=[]), e, (0, 0, 0), c['pix'] * 2, T, u
    if k == 'jet': c = J.cam('lobe'); return J.obj(), J.MK, np.array(c['eye']), J.VIEW['lobe'][1], c['pix'] * 2, 0, 1
    s = SH.SH[0]; c = SH.cam(2.6, W, H, s['most']); return SH.obj(0), dict(discs=[], jet=False, shells=['data/shell0.bin']), np.array(c['eye']), (0, 0, 0), c['pix'], 0, 1


def path(k, how, count):
    """Pictures of one motion: `turn` the disc's own (a rim orbit in 20 s; round a hole, one turn at 8 GM/c2 in 4 s), `slow` a camera turning round it by 6 degrees a second, `fast` 60 degrees a second."""
    o, mk, e, at, pix, T, u = scene(k); a = dict(still=0, turn=0, slow=6, fast=60)[how] * np.pi / 180 / 60; dt = 0
    if T and how != 'still':
        P = json.load(open(HERE + '/data/%s.json' % k))['P']; dt = T / 1200 if k != 'hole' else 2 * np.pi / (P['gm'] * (8 * P['M'])**-1.5) / 240
    return o, mk, [dict(cam=look(np.array(at) + spin(np.array(e) - at, a * i), at, pix), t=dt * i) for i in range(count)]


WAYS = {'2 fill': dict(block=[2, 1]), '4 fill': dict(block=[2, 2]), '8 fill': dict(block=[4, 2]), '16 fill': dict(block=[4, 4])}
def ways(o, frames, keep, few={}, blocks=((2, 2), (4, 2), (4, 4)), set={}, alone=True, plain=True):
    j = {'1': dict(block=[1, 1], few=dict(reuse=False))}
    for b in blocks:
        N = b[0] * b[1]; j['%d reuse' % N] = dict(block=list(b), few=few)
        if alone: j['%d alone' % N] = dict(block=list(b), few=dict(reuse=False))
        if plain: q = N**.5; j['%d plain' % N] = dict(block=[1, 1], few=dict(reuse=False), frames=[dict(f, cam=dict(f['cam'], w=round(W / q), h=round(H / q), pix=f['cam']['pix'] * q)) for f in frames[keep[0]:]], keep=[i - keep[0] for i in keep])
    return {k: dict(dict(objects=[o], frames=frames if 'reuse' in k else frames[keep[0]:], keep=keep if 'reuse' in k else [i - keep[0] for i in keep], set=set), **v) for k, v in j.items()}


def grow(a, w=W, h=H):
    y, x = np.mgrid[:h, :w]; H1, W1 = a.shape[:2]; q = h / H1
    return a if q == 1 else np.stack([map_coordinates(a[..., c], [(y + .5 - h / 2) / q + H1 / 2 - .5, (x + .5 - w / 2) / q + W1 / 2 - .5], order=1, mode='nearest') for c in range(a.shape[2])], -1)


def judge(a, t):
    """Pictures and truth [frame][h][w][4]; light is judged as the film sees it, so that a hot centre does not decide everything."""
    b = np.percentile((t[-1][..., :3] @ Y)[t[-1][..., :3] @ Y > 0], 90); f = lambda x: 1 - np.exp(-1.2 * (x[..., :3] @ Y) / b); A, B = f(a), f(t); m = G((B[-1] > .02).astype(float), 3) > .05; hp = lambda x: x - G(x, 1.2)
    e = A[-1] - B[-1]; s = (hp(A[-1])**2)[m].sum()**.5 / (hp(B[-1])**2)[m].sum()**.5; d = (A[-1] - A[-2]) - (B[-1] - B[-2]); S = lambda x: G(x, 2.); old = S(sum(B[-1 - i] - B[-1] for i in range(1, min(4, len(B))))); g = (S(e) * old)[m].sum() / max((old**2)[m].sum(), 1e-9) * min(3, len(B) - 1) if (old**2)[m].mean() > 1e-9 else 0.      # blurred a little: grain in the truth is not an older frame
    return dict(error=np.sqrt((e**2)[m].mean()), p99=np.percentile(abs(e)[m], 99), sharp=s, crawl=np.sqrt((d**2)[m].mean()), ghost=g, light=a[-1][..., :3].sum() / t[-1][..., :3].sum())


if __name__ == '__main__':
    k = sys.argv[1]; out = []
    for how in sys.argv[2:] or ['still', 'slow', 'fast', 'turn']:
        o, mk, fr = path(k, how, 20); w = ways(o, fr, [16, 17, 18, 19]); r = run(list(w.values()), mk); t = r[0]['pic']
        for name, z in zip(w, r):
            a = np.stack([grow(p) for p in z['pic']]); q = judge(a, t); out.append(dict(kind=k, how=how, way=name, **{x: float(y) for x, y in q.items()})); print('few', k, how, '%-9s' % name, ' '.join('%s %.4f' % x for x in q.items()), 'ms', z['ms'], flush=True); np.save(HERE + '/.cache/few_%s_%s_%s.npy' % (k, how, name.replace(' ', '')), a[-2:].astype(np.float16))
    json.dump(out, open(HERE + '/.cache/few_%s_%s.json' % (k, '_'.join(sys.argv[2:]) or 'all'), 'w'))
