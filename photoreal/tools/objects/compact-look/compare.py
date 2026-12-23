"""Reference, default and cheap settings side by side, and their differences raised 30 times. `python compare.py OUT` at W, SPP."""
from scenes2 import *
SET = dict(reference=dict(step_k=.45, levels=3), default=dict(step_k=1., levels=2), cheap=dict(step_k=2.4, levels=2, wind=0., dtex=0.))
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); rows = []; s, c, wt, stops, wb, note = VIEWS['nova_mid']; c = view(1.9, 66, -62, 36, (.05, 0, 0)); w = light(EYE, wt)[1]; ims = {}
    for n, k in SET.items():
        q = s(**k); q.render(c, 1); t = time.time(); ims[n] = q.render(c, SPP, sky(), w * 2e-4); print('%-10s steps %.1f in gas %.1f, %.2f s' % (n, *q.steps, time.time() - t), flush=True)
    r = {n: show(im, w, stops, wb, c) for n, im in ims.items()}; d = lambda n: np.clip(.5 + 30 * gaussian(r[n] - r['reference']), 0, 1)
    from scipy.ndimage import gaussian_filter
    def gaussian(x): return gaussian_filter(x, (1.5, 1.5, 0))
    top = np.concatenate([r['reference'], r['default'], r['cheap']], 1); bot = np.concatenate([gaussian(np.clip(.5 + 30 * (r['reference'] - gaussian_filter(r['reference'], (12, 12, 0))), 0, 1)), d('default'), d('cheap')], 1); D.save(o + '/settings.png', np.concatenate([top, bot], 0)); print('mean abs difference: default %.4f cheap %.4f' % tuple(np.abs(r[n] - r['reference']).mean() for n in ('default', 'cheap')))
