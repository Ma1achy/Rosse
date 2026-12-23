"""Two uncharged holes: how far the engine's optical medium is from (1) the exact static pair held apart by a strut
(Bach-Weyl) and (2) a superposed pair on a circular orbit, seen from the same distance. Total mass 1.
The three use different coordinates, so 'the same separation' has no unique meaning. The separation of each
reference is set so that the two shadows appear equally far apart; what is left is a true difference of shape.
  python3 pairs.py table weyl | table orbit | handover     (pictures: gallery.py pair orbit)
"""
import json, math, sys
import numpy as np
import numeric as N, ours as O, skies as S

RC = 100.0                                           # camera distance, GM/c^2 of the pair


def screen(half, w, h):
    x = (np.arange(w) + .5 - w / 2) / (w / 2) * half; y = (h / 2 - np.arange(h) - .5) / (w / 2) * half
    X, Y = np.meshgrid(x, y); return X, Y


def view(X, Y, C, A):
    """Directions from a camera on unit vector C, right along A (made perpendicular to C)."""
    r = A - (A @ C) * C; r /= np.linalg.norm(r); u = np.cross(r, -C); d = -C + X[..., None] / RC * r + Y[..., None] / RC * u
    return d / np.linalg.norm(d, axis=-1, keepdims=True), np.stack([-C, r, u])


def ours(m1, m2, d, C, X, Y, tight=False):
    """Holes on the z axis, heavier (m1) below; group() is the engine's own route for close holes."""
    M = m1 + m2; G = O.P.group([O.P.hole((0, 0, -d * m2 / M), m1), O.P.hole((0, 0, d * m1 / M), m2)], 600.0); L = O.P.Lenses()
    for g in G: L.add(g)
    D, F = view(X, Y, C, np.array([0, 0, 1.0])); st, _, E, _ = O.final(O.rho_of(RC) * C, D, L, O.TIGHT if tight else O.P.FAST); return st != 0, E @ F.T


def weyl(m1, m2, d, C, X, Y):
    M = m1 + m2; P = [m1, -d * m2 / M, m2, d * m1 / M, 0.]; s = math.hypot(C[0], C[1])
    x = np.array([math.sqrt(RC * RC - 2 * RC) * C[0], math.sqrt(RC * RC - 2 * RC) * C[1], (RC - 1) * C[2]])
    ax = np.stack([C, np.array([-C[1], C[0], 0]) / s, np.cross(C, np.array([-C[1], C[0], 0]) / s)]); D, F = view(X, Y, C, np.array([0, 0, 1.0]))
    st, E, _ = N.trace(N.WEYL, P, x, D @ ax.T, u=[1., 0, 0, 0], axes=ax, rout=1e6, cap=2e-3, tol=1e-8); return st != 0, E @ F.T


def orbit(m1, m2, d, C, X, Y, turn=1.0):
    """Superposed Kerr-Schild pair. turn = 0 holds it still. The phase makes the holes stand as in the still
    picture when the light passes them. Holes on +-x; hole m1 at -x to match the others."""
    M = m1 + m2; w = turn * math.sqrt(M / d ** 3); R = np.array([[0, 0, 1.0], [0, 1.0, 0], [-1.0, 0, 0]])       # z -> x
    c = R @ C; D, F = view(X, Y, C, np.array([0, 0, 1.0])); x = RC * c; ph = w * (RC + 2 * math.log(4 * RC / d))
    P = [m2, m1, 0., 0., d, ph, w, 0.]; ax = np.stack([c, *S.basis(-c)[1:]])
    st, E, _ = N.trace(N.PAIR, P, x, D @ (ax @ R).T, u=[1., 0, 0, 0], axes=ax, rout=3e4, cap=1.97, blow=60, tol=1e-7); return st != 0, E @ (F @ R.T).T


def gap(cap, X, Y):
    """Apparent distance of the two shadows' centres."""
    from scipy.ndimage import label
    l, n = label(cap); a = np.bincount(l.ravel(), minlength=n + 1); a[0] = 0; i = np.argsort(a)[-2:]
    if n < 2 or a[i].min() < 20: return np.nan
    p = [(X[l == k].mean(), Y[l == k].mean()) for k in i]; return math.dist(*p)


def matched(fn, m1, m2, d, C, X, Y, want):
    """Separation at which the reference shows its shadows as far apart as ours."""
    a, b = d, d * 1.03; fa, fb = (gap(fn(m1, m2, q, C, X, Y)[0], X, Y) - want for q in (a, b))
    for _ in range(3):
        if not np.isfinite(fa + fb) or abs(fb - fa) < 1e-4: return d
        c = b - fb * (b - a) / (fb - fa); a, fa = b, fb; b = c; fb = gap(fn(m1, m2, b, C, X, Y)[0], X, Y) - want
        if abs(fb) < .02: break
    return b


def shift(D, D0, X):
    """How far the picture is moved, in GM/c^2 on the screen plane: sky difference over the local stretch."""
    h = (X[0, 1] - X[0, 0]) / RC; g = np.hypot(np.linalg.norm(np.gradient(D0, axis=1), axis=-1), np.linalg.norm(np.gradient(D0, axis=0), axis=-1)) / h
    return S.angle(D, D0) / np.maximum(g, .3) * RC


CAMS = {'side by side': np.array([1.0, 0, 0]), 'one behind the other, 20 deg off': np.array([math.sin(math.radians(20)), 0, math.cos(math.radians(20))])}


def compare(m1, m2, d, cam, fn, w=150):
    C = CAMS[cam]; half = d / 2 + 14; X, Y = screen(half, w, int(w * .7)); c0, D0 = ours(m1, m2, d, C, X, Y); want = gap(c0, X, Y)
    dd = matched(fn, m1, m2, d, C, X, Y, want) if cam == 'side by side' and np.isfinite(want) else d
    c1, D1 = fn(m1, m2, dd, C, X, Y); k = ~c0 & ~c1; q = shift(D0, D1, X)[k]; cell = (X[0, 1] - X[0, 0]) ** 2
    return dict(d=d, matched=dd, m1=m1, cam=cam, against=fn.__name__, median=float(np.median(q)), p90=float(np.percentile(q, 90)), shadow_ours=float(c0.sum() * cell), shadow_ref=float(c1.sum() * cell), fate=float((c0 != c1).sum() * cell))


def table(which):
    R = []; fn = globals()[which]
    for m1 in (.5,) if which == 'orbit' else (.5, .8):
        for cam in CAMS:
            for d in (6., 10., 20., 40., 100.):
                q = compare(m1, 1 - m1, d, cam, fn); R.append(q); px = 1 / RC / S.PIX
                print('%-6s m1 %.1f %-32s d %5g (matched %6.2f) screen shift median %.3f 90%% %.3f GM/c2 = %.1f / %.1f px at 100 | shadow area ours %.1f ref %.1f, misplaced %.1f' % (which, m1, cam, d, q['matched'], q['median'], q['p90'], q['median'] * px, q['p90'] * px, q['shadow_ours'], q['shadow_ref'], q['fate']), flush=True)
    json.dump(R, open('results/pairs-%s.json' % which, 'w'), indent=1)


def handover():
    """Where a pair stops being one shared medium and becomes two separate holes: both routes against the exact static
    pair, for rays that pass within 200 of either hole. Sky error in pixels. Side by side and in line."""
    R = {}; rng = np.random.default_rng(5)
    for d in (600., 1000., 3000., 10000.):
        for nm, ang in (('side by side', 90.), ('nearly in line', 3.)):
            C = np.array([math.sin(math.radians(ang)), 0, math.cos(math.radians(ang))]); r = 3 * d; s = math.hypot(C[0], C[1]); x = O.rho_of(r) * C; H = [(np.array([0, 0, -d / 2]), .5), (np.array([0, 0, d / 2]), .5)]
            aim = np.array([H[i % 2][0] for i in range(600)]) + rng.normal(size=(600, 3)) * 60; D = aim - x; D /= np.linalg.norm(D, axis=1)[:, None]; ax = np.stack([C, np.array([0, 1., 0]), np.cross(C, [0, 1., 0])]); xw = np.array([math.sqrt(r * r - 2 * r) * C[0], 0, (r - 1) * C[2]])
            st, E, _ = N.trace(N.WEYL, [.5, -d / 2, .5, d / 2, 0.], xw, D @ ax.T, u=[1., 0, 0, 0], axes=ax, rout=1e9, cap=2e-3, tol=1e-9)
            for way in ('shared', 'separate'):
                hs = [O.P.hole(c, m) for c, m in H]; hs = O.P.group(hs, 600.) if way == 'shared' else hs; L = O.P.Lenses()
                for h in hs: L.add(h)
                so, _, F, _ = O.final(x, D, L); k = (st == 0) & (so == 0); e = S.angle(E, F)[k] / S.PIX; b = np.min([np.linalg.norm(np.cross(D[k], c - x), axis=1) for c, _ in H], 0); far = b > 15; R['%g %s %s' % (d, nm, way)] = q = [float(np.median(e[far])), float(np.percentile(e[far], 90))]; print('%6g apart, %-15s %-9s sky error median %.3f 90%% %.3f px' % (d, nm, way, *q), flush=True)
    json.dump(R, open('results/pairs-handover.json', 'w'), indent=1)


if __name__ == '__main__' and sys.argv[1] == 'handover': handover()
elif __name__ == '__main__': table(sys.argv[2])
