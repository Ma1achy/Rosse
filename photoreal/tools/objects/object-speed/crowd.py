"""Hundreds at once: 300 mixed objects, 6 to 40 pixels across, counted."""
import numpy as np, sys
from run import run
from same_light import KIND, f, r, u, view
import try_jet as J, try_shell as S
g = np.random.default_rng(3); W, H = 1512, 945; dist = 1000.; pix = 2 * np.tan(np.radians(20)) / W; LIFT = dict(bricks=1500., sheet=6000.); rec = []; n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
for i in range(n):
    px = 3 + 17 * g.random()**2; R = px * pix * dist; at = (g.random() - .5) * W * .95 * pix * dist * r + (g.random() - .5) * H * .95 * pix * dist * u; k = ('layer', 'bricks', 'sheet')[i % 3]; o, _, R0, _ = KIND[k]; X = np.linalg.qr(g.standard_normal((3, 3)))[0]; rec.append(dict(o, at=at.tolist(), size=R / R0, X=X[0].tolist(), Y=X[1].tolist(), **(dict(total=[.4, .4, .4], spread=.5) if k == 'layer' else dict(colours=(np.array(o['colours']) * LIFT[k]).tolist(), **(dict(tint=[LIFT[k]] * 3) if k == 'bricks' else {})))))
c = dict(eye=(-f * dist).tolist(), f=f.tolist(), r=r.tolist(), u=u.tolist(), pix=pix, w=W, h=H); a = run([dict(cam=c, objects=rec)], dict(discs=['disc'], jet=True, shells=['data/shell0.bin']))[0]
print('crowd', n, 'covered rays', int((a['reads'] > 0).sum()), 'all reads %.3g' % a['reads'].sum(), 'per pixel of the picture %.2f' % (a['reads'].sum() / W / H), 'ms', a['ms']); L = a['light']; np.save('.cache/crowd.npy', L)
