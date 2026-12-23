"""How many frames before rays put down where they fell beat today's tent. HST-like spread, a ray per 2 x 2 px and frame. 'tent + B': today's first frame under the shared finish."""
import sys, numpy as np, psf as M, real as R
for v in sys.argv[1:]:
    L = R.field(v, 'true'); P = R.spreads('hst'); T = L.truth(P); B = M.finish(M.with_pixel(P), M.spline())[0]; e = lambda I: 100 * R.score(I, T)['rms']
    for n in (1, 2, 3, 4, 8): print(v, n, 'frames: today %.1f, tent + B %.1f, H by share of the wide spot' % (e(M.today(L, P, L.h, L.w, 2, n)), e(M.today(L, P, L.h, L.w, 2, n, K=B))), ' '.join('%g: %.1f' % (q, e(M.shared(L, P, L.h, L.w, 2, n, eps=q, B=B, early=False))) for q in (.02, .1, .3, 1.)) + '; as built %.1f' % e(M.shared(L, P, L.h, L.w, 2, n, B=B)), flush=True)
