"""Small objects as cards against the same objects marched, 9 rays a pixel: python small.py pop|crowd. `pop`: light and difference of one object of each kind at several sizes."""
import json, sys
import numpy as np
from run import run
from same_light import KIND, view, gains, f, r, u, Y
import try_jet as J


def pop(kinds=None, sizes=(20, 14, 9, 6, 4, 2)):
    out = {}
    for k, (o, mk, R, _) in KIND.items():
        if kinds and k not in kinds: continue
        jobs = []; o = dict(o, total=[0, 0, 0], spread=.4 * R) if k == 'layer' else dict(o, spread=.4 * R)
        if k == 'bricks': o = dict(o, gain=gains(o, mk, R)[0])
        for px in sizes:
            c, a = view(R, px, int(2.6 * px + 16)); fine = dict(c, pix=c['pix'] / 5, w=c['w'] * 5, h=c['h'] * 5)
            for q, x in ((c, dict(small=[o], objects=[])), (c, dict(objects=[o])), (fine, dict(objects=[o]))): jobs.append(dict(frames=[dict(cam=q)] * (3 if 'small' in x else 1), keep=[2 if 'small' in x else 0], block=[1, 1], few=dict(reuse=False), plan=dict(fade=1 / 100), **x))
        z = run(jobs, mk)
        for i, px in enumerate(sizes):
            card, one, fine = [q['pic'][0][..., :3] @ Y for q in z[3 * i:3 * i + 3]]; n = card.shape[0]; fine = fine.reshape(n, 5, n, 5).mean((1, 3)); d = lambda a: np.sqrt(((a - fine)**2).sum() / (fine**2).sum()); out[k, px] = (card.sum() / fine.sum(), d(card), one.sum() / fine.sum(), d(one)); print('small %-6s radius %2d px: card light %.3f difference %.3f | marched, one ray: light %.3f difference %.3f' % (k, px, *out[k, px]), flush=True)
    return out


def many(n=300, w=1512, h=945, seed=3):
    """The crowd of crowd.py: 6 to 40 pixels across at 3024 x 1890, here at half that size."""
    g = np.random.default_rng(seed); dist = 1000.; pix = 2 * np.tan(np.radians(20)) / w; LIFT = dict(bricks=1500., sheet=6000.); rec = []; o, mk, R0, _ = KIND['bricks']; gain = gains(o, mk, R0)[0]
    for i in range(n):
        px = 3 + 17 * g.random()**2; R = px * pix * dist; at = (g.random() - .5) * w * .95 * pix * dist * r + (g.random() - .5) * h * .95 * pix * dist * u; k = ('layer', 'bricks', 'sheet')[i % 3]; o, _, R0, _ = KIND[k]; X = np.linalg.qr(g.standard_normal((3, 3)))[0]
        rec.append(dict(o, at=at.tolist(), size=R / R0, X=X[0].tolist(), Y=X[1].tolist(), **(dict(total=[.4, .4, .4], spread=.5) if k == 'layer' else dict(colours=(np.array(o['colours']) * LIFT[k]).tolist(), **(dict(tint=[LIFT[k]] * 3, gain=gain) if k == 'bricks' else {})))))
    return dict(eye=(-f * dist).tolist(), f=f.tolist(), r=r.tolist(), u=u.tolist(), pix=pix, w=w, h=h), rec


if __name__ == '__main__':
    if sys.argv[1] == 'pop': pop(sys.argv[2:], (20, 14, 9, 6))
    else:
        c, rec = many(); mk = dict(discs=['disc'], jet=True, shells=['data/shell0.bin']); a, b = run([dict(frames=[dict(cam=c)] * 9, keep=[8], block=[1, 1], few=dict(reuse=False), objects=[], small=rec, plan=dict(budget=64, fade=1 / 100)), dict(frames=[dict(cam=c)], keep=[0], block=[1, 1], few=dict(reuse=False), objects=rec)], mk)
        A, B = a['pic'][0], b['pic'][0]; print('crowd light %.4f' % (A[..., :3].sum() / B[..., :3].sum()), 'ms', a['ms'], b['ms']); np.save('.cache/crowd_cards.npy', A); np.save('.cache/crowd_marched.npy', B)
