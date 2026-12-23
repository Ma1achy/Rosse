"""Light over size: every kind from 200 pixels down to a tenth of one. The total comes from a small march of the object itself, from the direction it is seen.
    python same_light.py            prints a table and keeps .cache/handover.json"""
import json, sys, numpy as np
from run import run
import try_jet as J, try_shell as S
Y = np.array([.2126, .7152, .0722]); d = json.load(open('data/disc.json')); D = np.array([.55, -.75, .35]); D /= np.linalg.norm(D); f = -D; r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f)
KIND = dict(layer=(dict(kind='layer', size=1.), dict(discs=['disc'], jet=False, shells=[]), 1.25, 1.), bricks=(J.obj(), J.MK, float(np.hypot(np.hypot(*J.H['cells'][:2]), J.H['cells'][2]) / 2), 1.), sheet=(S.obj(0), dict(discs=[], jet=False, shells=['data/shell0.bin']), 1.04 * S.SH[0]['most'], 1.))


def view(R, px, n):
    """Object of bounding radius R seen px pixels across the radius, from far enough that rays run almost straight."""
    dist = 60 * R; pix = R / dist / px; return dict(eye=(-f * dist).tolist(), f=f.tolist(), r=r.tolist(), u=u.tolist(), pix=pix, w=n, h=n), (dist * pix)**2


def gains(o, mk, R):
    """Scattered light at the finest level over that at each coarser one, seen from the current direction; and the whole light, r g b."""
    dark = dict(o, colours=[[0, 0, 0]] * 3, total=[0, 0, 0], spread=1e9); px = [R * 1.2] + [R * 1.2 / 2**l for l in (1, 2, 3, 4)]; Q = [view(R, p, int(max(24, 2.1 * p + 8))) for p in px]; z = run([dict(cam=c, objects=[dark]) for c, a in Q] + [dict(cam=Q[0][0], objects=[dict(o, total=[0, 0, 0], spread=1e9)])], mk)
    s = [(q['light'] @ Y).sum() * a for q, (c, a) in zip(z, Q)]; whole = z[-1]['light']; L = whole @ Y; y, x = np.indices(L.shape) - (len(L) - 1) / 2; a = Q[0][1]
    return [float(s[0] / k) for k in s[1:]], whole.sum((0, 1)) * a, float(np.sqrt((L * (x * x + y * y)).sum() / L.sum() / 2 * a))


def table(sizes=(200, 100, 50, 25, 12, 8, 6, 5, 4, 3, 2, 1, .3), kinds=None):
    out = {}
    for k, (o, mk, R, size) in KIND.items():
        if kinds and k not in kinds: continue
        c, a = view(R, 40, 96); m = run([dict(cam=c, objects=[dict(o, total=[0, 0, 0])])], mk)[0]['light']; tot = m.sum((0, 1)) * a; L = m @ Y; y, x = np.indices(L.shape) - 47.5; spread = float(np.sqrt((L * (x * x + y * y)).sum() / L.sum() / 2 * a))
        if k == 'bricks': g, tot, spread = gains(o, mk, R); o = dict(o, gain=g); print('gains of scattered light', np.round(g, 3))
        jobs = []; ar = []
        for px in sizes: n = int(max(24, 2.6 * px + 16)); c, a = view(R, px, n); jobs.append(dict(cam=c, objects=[dict(o, total=tot.tolist(), spread=spread)])); ar.append(a)
        res = run(jobs, mk); out[k] = [(px, *(z['light'].sum((0, 1)) * a / tot).round(4).tolist(), float(z['reads'][z['reads'] > 0].mean()) if (z['reads'] > 0).any() else 0.) for px, z, a in zip(sizes, res, ar)]
        for q in out[k]: print(k, 'radius %5.1f px  light r g b over total %.3f %.3f %.3f  reads a covered pixel %.1f' % q)
    json.dump(out, open('.cache/handover.json', 'w')); return out


if __name__ == "__main__": table(kinds=sys.argv[1] if len(sys.argv) > 1 else None)
