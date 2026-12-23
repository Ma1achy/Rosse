"""One still hole: compare lensing-system with truth.py, print a table, draw the sheets.
  python3 holes.py table 0.9          one spin each; numbers to results/
  python3 holes.py still|spin <folder>
"""
import json, math, os, sys
import numpy as np
import ours as O, skies as S, truth as T

INC = {'equator': 90.0, '30 deg': 30.0, 'pole': 0.0}


def scene(r0, th=90.0, a=0.0):
    """Camera frame (looking at the hole) and sky frame (zero behind it)."""
    t = math.radians(th); n = np.array([math.sin(t), 0, math.cos(t)]); F = S.basis(-n)
    return t, (S.basis(n) if r0 < 3 else F), F            # inside r = 3 nearly all is black: look outward


def stretch(r0, t, d, D, a, h=1e-6):
    """Largest stretch d(sky)/d(view), from the exact map at two directions a millionth of a radian away."""
    u = np.where(np.abs(d[..., 2:]) < .9, [0, 0, 1.0], [1.0, 0, 0]); e = np.cross(d, u); e /= np.linalg.norm(e, axis=-1, keepdims=True); f = np.cross(d, e); g = []
    for v in (e, f):
        q = d + h * v; g.append((T.sky(r0, t, q / np.linalg.norm(q, axis=-1, keepdims=True), a)[1] - D) / h)
    E, G, K = (g[0] ** 2).sum(-1), (g[1] ** 2).sum(-1), (g[0] * g[1]).sum(-1); return np.sqrt((E + G) / 2 + np.sqrt((E - G) ** 2 / 4 + K * K))


def compare(r0, th, a, d, opt=None, rs=600.0, screen=True):
    """Errors over view directions d (h, w, 3), all in pixels of 60/3024 degrees.
    sky: angle between the two far directions. screen: how far a feature of the picture is moved (sky error over
    the largest local stretch; what the eye would see)."""
    t = math.radians(th); st, D, _ = T.sky(r0, t, d, a); so, E, n = O.hole_sky(r0, t, d, a, opt, rs)
    e = np.where((st == 0) & (so == 0), S.angle(D, E), np.nan) / S.PIX
    big = stretch(r0, t, d, D, a) if screen else np.ones(st.shape); ok = np.isfinite(e); scr = np.where(ok, e / np.maximum(big, 1e-9), np.nan)
    return dict(st=st, D=D, so=so, E=E, sky=e, screen=scr, wrong=(st != so), steps=n)


def numbers(c):
    e, s = c['sky'][np.isfinite(c['sky'])], c['screen'][np.isfinite(c['screen'])]; q = lambda x, p: float(np.percentile(x, p)) if x.size else None
    return dict(sky_median=q(e, 50), sky_99=q(e, 99), sky_max=q(e, 100), screen_median=q(s, 50), screen_99=q(s, 99), screen_max=q(s, 100), fate_wrong=int(c['wrong'].sum()), rays=int(c['st'].size))


def edge_ours(r0, th, a, n=48, opt=None):
    """Shadow edge of the code under test along n spokes from the shadow's own centre, by bisection on capture, against
    the exact curve: distance in pixels of view angle."""
    t = math.radians(th); K = T.shadow_edge(r0, max(t, 1e-6), a, n=20000) @ T.frame(max(t, 1e-6)); c = K.mean(0); c /= np.linalg.norm(c)
    # middle of the shadow, or of the bright window when the shadow is more than half the sky
    F = S.basis(c); an = np.arctan2(K @ F[2], K @ F[1]); ro = np.arctan2(np.hypot(K @ F[1], K @ F[2]), K @ F[0]); i = np.argsort(an)
    g = (np.arange(n) + .5) / n * 2 * np.pi - np.pi; ex = np.interp(g, an[i], ro[i], period=2 * np.pi)
    lo, hi = np.maximum(ex - .02, 0), ex + .02; f = lambda q: O.hole_sky(r0, t, np.cos(q)[:, None] * F[0] + np.sin(q)[:, None] * (np.cos(g)[:, None] * F[1] + np.sin(g)[:, None] * F[2]), a, opt)[0]
    s0 = f(lo)
    for _ in range(40): m = (lo + hi) / 2; k = f(m) == s0; lo = np.where(k, m, lo); hi = np.where(k, hi, m)
    return (lo - ex) / S.PIX


VIEW = {1000.0: 14, 100.0: 50, 30.0: 80, 10.0: 115, 2.1: 80}


def dirs(r0, B, w, h, ss=1):
    if r0 in VIEW: return S.view(B, VIEW[r0], w, h, ss)
    return S.allsky(B, w, ss)


def panels(r0, th, a, w=1200, sky="grid", ss=2, step=None, opt=None):
    t, B, F = scene(r0, th, a); h = 750 if r0 in VIEW else w // 2; fn = S.SKIES[sky]
    step = step or {1000.0: 2.0, 100.0: 5.0}.get(r0, 10.0); kw = dict(step=step, half=step * .022) if sky == 'grid' else {}
    d = dirs(r0, B, w, h, ss); c = compare(r0, th, a, dirs(r0, B, w, h), opt, screen=False)
    free = S.paint(fn, d, np.zeros(d.shape[:-1], int), F, ss, **kw)
    so, E, _ = O.hole_sky(r0, t, d, a, opt); mine = S.paint(fn, E, so, F, ss, **kw)
    K = T.shadow_edge(r0, max(t, 1e-6), a) @ T.frame(max(t, 1e-6)); xy = S.to_view(K, B, VIEW[r0], w, h) if r0 in VIEW else S.to_allsky(K, B, w)
    over = S.polyline(S.exact_lines(mine, c['D'], c['st'], F, step), xy, (1, .1, .9))
    # colours over the error: contours at 0.001, 0.01, 0.1, 1 pixel
    em = S.key(S.error_map(np.nan_to_num(c['sky']), c['st'] != 0, c['wrong'])); q = numbers(c)
    nm = 'r = %g GM/c²' % r0 + (', spin %g, %s' % (a, 'from the pole' if th == 0 else 'spin axis %g° from the view' % th if th < 90 else 'from the equator') if a else ', no spin')
    v = '%g° across%s' % (VIEW[r0], ', looking away from the hole' if r0 < 3 else '') if r0 in VIEW else 'whole sky, 360 × 180°'
    return [[S.label(free, 'No lens', nm + '; ' + v + '. Grid %g°, zero dead behind the hole' % step), S.label(mine, 'Our lensed picture', nm)],
            [S.label(over, 'Exact lines on top', 'Cyan: exact grid lines. Magenta: exact shadow edge. They must cover the white lines and the black edge'),
             S.label(em, 'Direction error against the exact answer', 'In pixels of a 3024-pixel, 60° picture. Median %.1e, 99%% %.1e, largest %.1e. Wrong fate (pink): %d of %d rays' % (q['sky_median'], q['sky_99'], q['sky_max'], q['fate_wrong'], q['rays']))]], q


def still(out, *which):
    for i, r0 in enumerate((1000.0, 100.0, 30.0, 10.0, 6.0, 3.01, 2.1)):
        if which and str(i + 1) not in which: continue
        p, q = panels(r0, 90, 0.0); S.sheet('%s/still-%d-r%g.png' % (out, i + 1, r0), p); print(r0, q, flush=True)


def spin(out, *which):
    for a in [float(x) for x in which] or (.5, .9, .998):
        for nm, th in INC.items():
            p, q = panels(10.0, th, a); S.sheet('%s/spin-%g-%s.png' % (out, a, nm.replace(' ', '')), p); print(a, nm, q, flush=True)


def table(a, tag=''):
    R = []
    for a, incs in ((a, INC if a else ('equator',)),):
        for nm in incs:
            for r0 in (1000.0, 100.0, 30.0, 10.0, 6.0, 3.01, 2.1):
                th = INC[nm]; t, B, F = scene(r0, th, a); c = compare(r0, th, a, dirs(r0, B, 400, 250 if r0 in VIEW else 200)); q = numbers(c)
                e = edge_ours(r0, th, a); q.update(r=r0, spin=a, seen_from=nm, edge_max=float(np.abs(e).max()), steps=float(c['steps'].mean())); R.append(q)
                print('a %.3f %-8s r %-6g sky med %.1e 99%% %.1e max %.1e | screen max %.1e | fate %d | edge %.1e' % (a, nm, r0, q['sky_median'], q['sky_99'], q['sky_max'], q['screen_max'], q['fate_wrong'], q['edge_max']), flush=True)
    os.makedirs('results', exist_ok=True); json.dump(R, open('results/holes%s-%g.json' % (tag, a), 'w'), indent=1)


if __name__ == '__main__':
    if sys.argv[1] == 'table': table(float(sys.argv[2]), *sys.argv[3:])
    else: os.makedirs(sys.argv[2], exist_ok=True); globals()[sys.argv[1]](*sys.argv[2:])
