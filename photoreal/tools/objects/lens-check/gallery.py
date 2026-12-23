"""Sheets other than the plain one-hole grids. python3 gallery.py <folder> skies dots charged fall surface disc pair orbit cluster joins"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
import cases as K, holes as H, numeric as N, ours as O, pairs as Q, skies as S, truth as T
P = O.P; HERE = os.path.dirname(os.path.abspath(__file__)); W, HT = 1000, 640
LINES = 'Cyan: exact lines. Magenta: exact edge of the shadow'


def big(a, k): return np.repeat(np.repeat(a, k, 0), k, 1)
def etext(e): e = e[np.isfinite(e)]; return 'Pixels of a 3024-pixel, 60° picture. Median %.1e, 99%% %.1e, largest %.1e' % (np.median(e), np.percentile(e, 99), e.max())


def skies(out):
    for a, th, tag in ((0., 90., 'no-spin'), (.9, 90., 'spin-0.9')):
        t, B, F = H.scene(30., th, a); d2 = S.view(B, 80, W, HT, 2); d = S.view(B, 80, W, HT); so, E, _ = O.hole_sky(30., t, d2, a); st, D, _ = T.sky(30., t, d, a); xy = S.to_view(T.shadow_edge(30., t, a) @ T.frame(t), B, 80, W, HT); rows = []
        for nm, ti, tx, pol in (('quarters', 'Four coloured quarters', 'Inside the ring the colours must be swapped across the centre, once more inside the next ring', None), ('rings', 'Rings by angle from the axis, 15° each', 'White is dead behind the hole. Repeats show the order of the image', 15.), ('checker', 'Checker, 10°', '', None), ('letters', 'Poster with letters', 'Outside the ring upright and readable; inside turned through half a circle, stretched and mirrored', None)):
            k = {} if nm != 'rings' else {}; z = np.zeros(d2.shape[:2], int); free = S.paint(S.SKIES[nm], d2, z, F, 2, **k); mine = S.paint(S.SKIES[nm], E, so, F, 2, **k); over = mine if nm == 'letters' else S.exact_lines(mine, D, st, F, 10., pol, colour=(1, 1, 1) if nm == 'quarters' else (.1, 1, .95)); over = S.polyline(over, xy, (1, .1, .9))
            rows.append([S.label(free, ti + ', no lens', tx), S.label(mine, 'Our lensed picture', 'r = 30 GM/c², %s, 80° across' % ('no spin' if not a else 'spin 0.9, seen from the equator')), S.label(over, 'Exact lines on top', LINES if nm != 'quarters' else 'White: exact lines every 10°. Magenta: exact edge')])
        S.sheet('%s/skies-%s-a.png' % (out, tag), rows[:2]); S.sheet('%s/skies-%s-b.png' % (out, tag), rows[2:])


def dots(out):
    """Numbered far points and every image of each; circles are the exact places."""
    import points as R
    r0 = 30.; w, h, fov = 1400, 1000, 100.; B = S.basis([-1., 0, 0]); eye = np.array([O.rho_of(r0), 0, 0]); p = 2 * math.tan(math.radians(fov) / 2) / w; cam = (eye, np.stack([B[1], B[2], B[0]]), p, w, h); L, Te = O.one_hole().arrays()
    pol = [(0.8, 40), (6, 200), (12, 310), (18, 95), (25, 160), (34, 20), (42, 250), (60, 330), (90, 70), (130, 180), (179, 0)]; rows = []; far = 1e9; st = []
    for be, az in pol: be, az = math.radians(be), math.radians(az); st.append([-math.cos(be) * far, math.sin(be) * math.cos(az) * far, math.sin(be) * math.sin(az) * far, 1, 5800, 0])
    M = R.mesh(*cam, 2, L, Te, P.FAST, 24.); im, c = R.solve(*cam, M, L, Te, P.FAST, np.array(st), 10)
    can = Image.new('RGB', (w, h), (14, 16, 22)); g = ImageDraw.Draw(can); free = Image.new('RGB', (w, h), (14, 16, 22)); gf = ImageDraw.Draw(free); col = [(255, 90, 80), (90, 190, 255), (255, 200, 60), (120, 230, 130), (230, 130, 255), (255, 150, 60), (120, 240, 230), (250, 140, 180), (190, 210, 120), (170, 170, 255), (230, 230, 230)]
    sh = math.tan(T.shadow_static(r0)) / p; g.ellipse([w / 2 - sh, h / 2 - sh, w / 2 + sh, h / 2 + sh], fill=(0, 0, 0), outline=(255, 30, 230), width=2); worst = 0; miss = 0; n = 0; f = S.font(19)
    for i, ((be, az), cl) in enumerate(zip(pol, col)):
        be, az = math.radians(be), math.radians(az); v = np.array([-math.cos(be), math.sin(be) * math.cos(az), math.sin(be) * math.sin(az)]); q = v @ B.T
        if q[0] > 0:
            x, y = w / 2 + q[1] / q[0] / p, h / 2 - q[2] / q[0] / p; gf.ellipse([x - 7, y - 7, x + 7, y + 7], fill=cl); gf.text((x + 11, y - 12), str(i + 1), font=f, fill=cl)
        for k, (ps, gain, par) in enumerate(K.point_images(r0, 1e9, be, 2)):
            if abs(ps) > 1.2: continue
            u = np.array([math.cos(ps), math.sin(ps) * math.cos(az), math.sin(ps) * math.sin(az)]); x, y = w / 2 + u[1] / u[0] / p, h / 2 - u[2] / u[0] / p
            if not (0 < x < w and 0 < y < h): continue
            n += 1; g.ellipse([x - 13, y - 13, x + 13, y + 13], outline=(255, 255, 255), width=1); dd = np.hypot(im[i, :c[i], 0] - x, im[i, :c[i], 1] - y) if c[i] else np.array([1e9]); j = dd.argmin()
            if dd[j] < 1: worst = max(worst, dd[j] * p / (1 + (x - w / 2) ** 2 * p * p) / S.PIX); xx, yy = im[i, j, :2]; s = 7 if k < 2 else 4; g.ellipse([xx - s, yy - s, xx + s, yy + s], fill=cl); g.text((xx + 15, yy - 13), '%d%s' % (i + 1, 'abcd'[k]), font=f, fill=cl)
            else: miss += 1; g.ellipse([x - 13, y - 13, x + 13, y + 13], outline=(255, 60, 60), width=2)
    S.sheet(out + '/dots.png', [[S.label(np.asarray(free) / 255., 'Numbered far points, no lens', 'Point 1 is 0.8° from dead behind the hole, point 11 is 1° from dead behind the camera (not in view)'), S.label(np.asarray(can) / 255., 'Every image of every point, r = 30 GM/c²', 'Filled: ours. White circle: exact. a, b first pair of images, c, d after one more turn. Worst miss %.4f px; %d of %d not found (red circles, all of the second pair, thousands of times fainter)' % (worst, miss, n))]])


def charged(out):
    Z, R = K._metrics()
    for a, q in ((0., .9), (.6, .7)):
        th = 1.4; t, B, F = H.scene(10., math.degrees(th), a); d = S.view(B, 115, W, HT); dq = d[1::2, 1::2]; s = dq.reshape(-1, 3) @ T.frame(th).T; m = Z.pd_record(1., a, q); y = R.trace(m, R.launch(m, R.place(m, 10., th), s, frame='zamo'), 1e-8, sky=1e6); so = big(y.status.reshape(HT // 2, W // 2), 2); E = big(y.dir.reshape(HT // 2, W // 2, 3), 2); d = big(dq, 2); st, D, _ = T.sky(10., th, d, a, q)
        e = np.where((st == 0) & (so == 0), S.angle(D, E), np.nan) / S.PIX; u = T.sky(10., th, d, a)[1:]; free = S.paint(S.grid, S.view(B, 115, W, HT, 2), np.zeros((2 * HT, 2 * W), int), F, 2, half=.22); mine = S.paint(S.grid, E, so, F, 1, half=.22); full = T.sky(10., th, S.view(B, 115, W, HT), a, q)
        over = S.polyline(S.exact_lines(mine, full[1], full[0], F), S.to_view(T.shadow_edge(10., th, a, q) @ T.frame(th), B, 115, W, HT), (1, .1, .9)); over = S.polyline(over, S.to_view(T.shadow_edge(10., th, a) @ T.frame(th), B, 115, W, HT), (1, .75, .1))
        S.sheet('%s/charged-spin%g.png' % (out, a), [[S.label(free, 'No lens', 'r = 10 GM/c², 115° across'), S.label(mine, 'Charged hole, traced by cloud/metrics', 'Charge %g, spin %g. The path code of lensing-system has no charge yet. Traced at every second pixel' % (q, a))], [S.label(over, 'Exact lines on top', LINES + '. Orange: the edge without charge'), S.label(S.key(S.error_map(np.nan_to_num(e), st != 0, st != so)), 'Direction error', etext(e))]])


def fall(out):
    Z, R = K._metrics(); rows = []; B = S.basis([-1., 0, 0])
    for r in (30., 6., 3., 2., 1., .3):
        d = S.allsky(B, W); s = d.reshape(-1, 3); m = Z.schwarzschild(); kw = {}
        if r <= 2: m = m.with_chart(-1.); kw = dict(capture=1e-3)
        q = d[:W // 4, W // 2:]; s = q.reshape(-1, 3); y = R.trace(m, R.launch(m, np.array([r, 0, 0.]), np.c_[s[:, 0], -s[:, 2], s[:, 1]], frame='fall'), 1e-8, sky=1e6, **kw); so = y.status.reshape(q.shape[:2]); E = y.dir.reshape(q.shape)
        so = np.hstack([so[:, ::-1], so]); E = np.hstack([E[:, ::-1] * [1, -1, 1], E]); so = np.vstack([so, so[::-1]]); E = np.vstack([E, E[::-1] * [1, 1, -1]]); st, D, g = T.fall_sky(r, d); e = np.where((st == 0) & (so == 0), S.angle(D, E), np.nan) / S.PIX
        mine = S.paint(S.grid, E, so, B, 1, half=.22); rows.append([S.label(mine, 'Falling in from rest, r = %g GM/c²' % r, 'Whole sky, hole in the middle, traced by cloud/metrics' + ('. Inside the horizon' if r < 2 else '')), S.label(S.exact_lines(mine, D, st, B), 'Exact lines on top', etext(e) + '. Fate wrong: %d of %d' % ((st != so).sum(), st.size))])
    S.sheet(out + '/falling-in.png', rows)


def _digits(nx, ny, w=128, col=lambda i, j: ((205, 70, 55) if (i + j) % 2 else (235, 205, 120)), text=None):
    im = Image.new('RGB', (nx * w, ny * w)); g = ImageDraw.Draw(im); f = S.font(int(w * .5))
    for j in range(ny):
        for i in range(nx): c = col(i, j); g.rectangle([i * w, j * w, i * w + w, j * w + w], fill=c); g.text((i * w + w / 2, j * w + w / 2), text(i, j) if text else str(j * nx + i + 1), font=f, fill=(15, 15, 20), anchor='mm')
    return np.asarray(im, float) / 255


def surface(out):
    tex = _digits(12, 6, 128, lambda i, j: [(230, 120, 70), (90, 150, 220), (240, 200, 90), (120, 190, 130)][(i + j) % 4])
    def paint(o):
        lo, la = np.arctan2(o[..., 1], o[..., 0]), np.arcsin(np.clip(o[..., 2], -1, 1)); k = np.isfinite(lo); x = np.where(k, (np.nan_to_num(lo) / 2 / np.pi + .5) * tex.shape[1], 0).astype(int) % tex.shape[1]; y = np.clip(np.where(k, (.5 - np.nan_to_num(la) / np.pi) * tex.shape[0], 0), 0, tex.shape[0] - 1).astype(int); c = tex[y, x]; c[~k] = [.05, .055, .07]; return c
    for R in (6., 4.):
        r0 = 20.; B = S.basis([-1., 0, 0]); fov = 3.6 * math.degrees(math.asin(R / math.sqrt(1 - 2 / R) * math.sqrt(1 - 2 / r0) / r0)); d = S.view(B, fov, W, HT); o = K.surf_ours(r0, R, d); t, A = K.surf_true(r0, R, d)
        n = np.array([O.rho_of(r0), 0, 0]); b = d @ n; q = b * b - (n @ n - O.rho_of(R) ** 2); fl = np.where((q > 0)[..., None], (n + d * (-b - np.sqrt(np.maximum(q, 0)))[..., None]) / O.rho_of(R), np.nan)
        k = np.isfinite(A); over = S.exact_lines(paint(o), np.where(k[..., None], t, 0), (~k).astype(int), np.eye(3), 15.); lim = math.asin(R / math.sqrt(1 - 2 / R) * math.sqrt(1 - 2 / r0) / r0); a = np.linspace(0, 6.2832, 800); over = S.polyline(over, S.to_view(np.cos(lim) * B[0] + np.sin(lim) * (np.cos(a)[:, None] * B[1] + np.sin(a)[:, None] * B[2]), B, fov, W, HT), (1, .1, .9)); e = np.where(k & np.isfinite(o[..., 0]), S.angle(o, t), np.nan) / S.PIX * R / r0
        S.sheet('%s/hard-surface-R%g.png' % (out, R), [[S.label(paint(fl), 'Bending off', 'Star-like body of one GM/c² with a hard surface at %g, seen from %g. 72 numbered tiles, 30° each' % (R, r0)), S.label(paint(o), 'Ours, bending on', 'More than half the surface shows: tiles from the far side appear at the edge')], [S.label(over, 'Exact lines on top', 'Cyan: exact surface lines every 15°. Magenta: exact outline'), S.label(S.key(S.error_map(np.nan_to_num(e), ~k, k != np.isfinite(o[..., 0]))), 'Error of the surface point', etext(e))]])


def disc(out):
    ntex, rtex = 24, 5; tex = _digits(ntex, rtex, 128, lambda i, j: [(214, 84, 62), (238, 196, 92), (92, 146, 214), (120, 188, 128)][(i + 2 * j) % 4], lambda i, j: str(i + 1) if j % 2 == 0 else 'ABCDEFGHJKLMNPQRSTUVWXYZ'[i]); ri, ro = 6., 21.
    def paint(r, ph):
        k = np.isfinite(r) & (r > ri) & (r < ro); x = (np.nan_to_num(ph) / 2 / np.pi % 1 * tex.shape[1]).astype(int) % tex.shape[1]; y = np.clip((np.nan_to_num(r) - ri) / (ro - ri) * tex.shape[0], 0, tex.shape[0] - 1).astype(int); c = tex[y, x]; c[~k] = np.nan; return c, k
    def comp(Hr, Hp, st):
        c = np.zeros(Hr.shape[:2] + (3,)) + [.05, .055, .07]; c[st != 0] = 0
        for j in range(Hr.shape[-1])[::-1]: q, k = paint(Hr[..., j], Hp[..., j]); q = q * (1 - .22 * j); c[k] = q[k]
        return c
    for a, inc in ((0., 80), (.9, 75)):
        t = math.radians(inc); r0 = 50.; n = np.array([math.sin(t), 0, math.cos(t)]); B = S.basis(-n); fov = 54; d = S.view(B, fov, W, HT); G = K.disc_ours(r0, t, a, d, P.DENSE); st, D, _ = T.sky(r0, t, d, a); so = O.hole_sky(r0, t, d, a)[0]; c, Z, lam, w = T.planes(r0, t, d, a, nmax=3)
        x = O.rho_of(r0, a) * n; s = -x[2] / d[..., 2]; q = x + d * s[..., None]; fr = np.where(s > 0, np.hypot(q[..., 0], q[..., 1]), np.nan)[..., None]; fp = np.arctan2(q[..., 1], q[..., 0])[..., None]; fr = np.where(np.isfinite(fr), fr + 1, fr); b = np.linalg.norm(np.cross(x, d), axis=-1)
        mine = comp(G[..., 0], G[..., 1], so); over = mine.copy(); free = comp(fr, fp, ((b < 2) & ~(s < np.linalg.norm(x))).astype(int)); done = np.zeros(st.shape, bool)
        for j in range(3):
            r, ph = Z[..., j, 0], Z[..., j, 1]; k = np.isfinite(r) & (r > ri) & (r < ro) & ~done; al = np.zeros(st.shape)
            for f, wr in (((r - ri) / 3, None), (ph / (2 * np.pi / ntex), ntex)): dd, g = S._dist(np.where(np.isfinite(f), f, 1e9), wr); v = np.clip(1.2 - dd, 0, 1); v[(g > .5) | ~k] = 0; al = np.maximum(al, v)
            over = over * (1 - al[..., None]) + np.array([.05, .06, .12] if j == 0 else [1, 0, 1]) * al[..., None]; done |= np.isfinite(r) & (r > ri) & (r < ro)
        p, q = Z[..., 0, 0] * np.exp(1j * Z[..., 0, 1]), G[..., 0, 0] * np.exp(1j * G[..., 0, 1]); k = np.isfinite(p) & (np.abs(p) > ri) & (np.abs(p) < ro); st_ = np.fmax(np.abs(np.gradient(p, axis=1)), np.abs(np.gradient(p, axis=0))) / (2 * math.tan(math.radians(fov) / 2) / W); e = np.where(k, np.abs(p - q) / np.maximum(st_, 1e-9), np.nan) / S.PIX
        S.sheet('%s/disc-spin%g.png' % (out, a), [[S.label(free, 'Bending off', 'Flat numbered disc, 6 to 21 GM/c², camera at 50, %d° from the axis' % inc), S.label(mine, 'Ours, bending on', 'Far side (tiles 12, 13 / M, N) lifted over the hole; its underside shows below. Later images darkened')], [S.label(over, 'Exact tile edges on top', 'Dark lines: exact first image. Magenta: exact second and third images'), S.label(S.key(S.error_map(np.nan_to_num(e), ~k, k & ~np.isfinite(np.abs(q)))), 'Error of the first image, on the screen', etext(e))]])


def _pair(out, fn, name, d, title, w=500, h=350):
    m1 = m2 = .5; C = Q.CAMS['side by side']; half = d / 2 + 14; X, Y = Q.screen(half, 1000, 700); c0, D0 = Q.ours(m1, m2, d, C, X, Y); x, y = Q.screen(half, 150, 105); want = Q.gap(Q.ours(m1, m2, d, C, x, y)[0], x, y); dd = Q.matched(fn, m1, m2, d, C, x, y, want)
    X1, Y1 = Q.screen(half, w, h); c1, D1 = fn(m1, m2, dd, C, X1, Y1); k = 1000 // w; F = np.eye(3); V, _ = Q.view(X, Y, C, np.array([0, 0, 1.])); V = V @ S.basis(-C).T if False else np.stack([np.ones_like(X), X / Q.RC, Y / Q.RC], -1); V /= np.linalg.norm(V, axis=-1, keepdims=True)
    mine = S.paint(S.grid, D0, c0.astype(int), F, 1, half=.22); free = S.paint(S.grid, V, np.zeros(c0.shape, int), F, 1, half=.22)
    # reference lines at their own resolution, drawn double size
    one = np.zeros((h, w, 3)); ln = S.exact_lines(one, D1, c1.astype(int), F, 10., width=.35, colour=(1, 1, 1))[..., :1]; ed = np.zeros((h, w), bool); ed[1:, :] |= c1[1:] != c1[:-1]; ed[:, 1:] |= c1[:, 1:] != c1[:, :-1]
    over = mine * (1 - big(ln, k)) + np.array([.1, 1, .95]) * big(ln, k); over[big(ed, k)] = [1, .1, .9]
    sub = lambda z: z[k // 2::k, k // 2::k]; X2, Y2 = X1, Y1; c2, D2 = Q.ours(m1, m2, d, C, X2, Y2); e = np.where(~c1 & ~c2, Q.shift(D2, D1, X2), np.nan); px = e / Q.RC / S.PIX
    S.sheet('%s/%s.png' % (out, name), [[S.label(free, 'No lens', 'Camera at 100 GM/c² of the pair, %.0f° across' % math.degrees(2 * math.atan(half / 100))), S.label(mine, 'Two holes of equal mass, %g GM/c² apart' % d, 'Ours: static optical medium, no charge, no spin')], [S.label(over, title, 'Cyan, magenta: the reference, its separation set to %.2f so that the shadows stand equally far apart' % dd), S.label(S.key(S.error_map(big(np.nan_to_num(px), k), big(c1 & c2, k), big(c1 != c2, k), hi=100., lo=1e-4), hi=100., lo=1e-4), 'How far features are displaced', 'In pixels at this distance. Median %.2f, 90%% %.1f px (%.3f, %.2f GM/c²). Pink: dark in one only' % (*np.nanpercentile(px, [50, 90]), *np.nanpercentile(e, [50, 90])))]])


def pair(out): _pair(out, Q.weyl, 'two-holes-10', 10., 'Exact static pair on top'); _pair(out, Q.weyl, 'two-holes-40', 40., 'Exact static pair on top')
def orbit(out): _pair(out, Q.orbit, 'two-holes-orbiting-20', 20., 'Orbiting pair (superposed) on top', 250, 175)


def cluster(out):
    import masses as M
    asec = math.pi / 648000; D1, D2 = 1400., 5200.; c = 5.; mh = 1e15 * M.MSUN_MPC; r2 = M.nfw_r200_kpc(1e15) / 1e3; rs = r2 / c; k = mh / (math.log(6) - 5 / 6); core, cut = 1e-4, .05; mg = 2 * math.pi * (220 / 299792.458) ** 2 * cut; mb = 1e11 * M.MSUN_MPC; g = np.array([18 * asec * D1, 0.]); zg = D1 - .3
    L = P.Lenses().extended((0, 0, D1), M.nfw(mh, c, r2, 14, (2e-3, 60)), plane=1).extended((*g, zg), M.dpie(mg, core, cut, 14), plane=2).add(P.hole((*g, zg), mb))
    def truth(u):
        x = u * D1; R = np.linalg.norm(x, axis=-1); q = x - g; r = np.linalg.norm(q, axis=-1); a = q / r[..., None] * (K.pj_bend(mg, core, cut, r) + 4 * mb / r)[..., None]; y = x - a * .3; b = y / np.linalg.norm(y, axis=-1)[..., None] * K.nfw_bend(k, rs, np.linalg.norm(y, axis=-1))[..., None]; return (y - (a + b) * (D2 - D1) - a * 0) / D2 + (u * D1 - x) / D2 + u * (D2 - D1) / D2
    for fov, ctr, nm, step in ((90., (0, 0), 'cluster', 5.), (8., (18, 0), 'hole-in-galaxy-in-cluster', 1.)):
        def ang(ss): x = ((np.arange(W * ss) + .5) / ss - W / 2) * fov / W + ctr[0]; y = (HT / 2 - (np.arange(HT * ss) + .5) / ss) * fov / W + ctr[1]; X, Y = np.meshgrid(x, y); return np.stack([X, Y], -1) * asec
        def mine(u): d = np.concatenate([u, np.ones(u.shape[:-1] + (1,))], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True); st, X, E, _ = O.final(np.zeros(3), d, L); return (X[..., :2] + E[..., :2] / E[..., 2:] * (D2 - X[..., 2:])) / D2
        # draw as if one arcsecond were one degree: the same skies serve
        up = lambda v: (lambda q: np.stack([np.cos(q[..., 0]) * np.cos(q[..., 1]), np.sin(q[..., 0]) * np.cos(q[..., 1]), np.sin(q[..., 1])], -1))(np.radians(v / asec)); F = np.eye(3); u2 = ang(2); u = ang(1); a, b = mine(u), truth(u); e = np.linalg.norm(a - b, axis=-1) / asec; z = np.zeros(u.shape[:2], int); kw = dict(step=step, half=step * .025)
        im = S.paint(S.grid, up(mine(u2)), np.zeros(u2.shape[:2], int), F, 2, **kw)
        S.sheet('%s/%s.png' % (out, nm), [[S.label(S.paint(S.grid, up(u2), np.zeros(u2.shape[:2], int), F, 2, **kw), 'No lens', '%g arcsec across, grid %g arcsec on a source sheet at 5200 Mpc' % (fov, step)), S.label(im, 'Ours', '10¹⁵ Msun cluster; at 18 arcsec right a 220 km/s galaxy 300 kpc nearer, with a 10¹¹ Msun hole')], [S.label(S.exact_lines(im, up(b), z, F, step), 'Published lens formulas on top', 'NFW (Bartelmann), truncated isothermal, point mass, on two planes'), S.label(S.key(S.error_map(e / .1, z != 0, z != 0)), 'Error of the source position', 'In pixels of 0.1 arcsec. Median %.3f, 99%% %.2f, largest %.2f arcsec' % (np.median(e), np.percentile(e, 99), e.max()))]])


def joins(out):
    """Error maps before and after the repair, from the unrepaired code kept on cloud/lensing-system."""
    old = os.path.join(HERE, 'other', 'before'); os.makedirs(old, exist_ok=True); top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=HERE, text=True).strip()
    for f in ('path.py', 'metrics.py', 'masses.py'): open(os.path.join(old, f), 'w').write(subprocess.check_output(['git', 'show', 'origin/cloud/lensing-system:photoreal/tools/objects/lensing-system/' + f], cwd=top, text=True))
    rows = []
    for rho, fov, a, tx in ((1e4, 2.4, 0., 'camera at 10,000: the circle is closest approach 150, where one bend hands over to the integrator'), (601., 60., 0., 'camera at 601, just outside the integrated sphere'), (30., 80., .998, 'camera at 30, spin 0.998')):
        r = O.r_of(rho, a); t, B, F = H.scene(r, 90., a); d = S.view(B, fov, W, HT); np.save(old + '/d.npy', d); code = "import sys,numpy as np; sys.path.insert(0,%r); import path as P; from numba import njit,prange\n@njit(parallel=True)\ndef f(x,D,L,T,o):\n    n=len(D); E=np.empty((n,3)); s=np.empty(n)\n    for i in prange(n):\n        q=P.final(x,D[i],L,T,o); s[i]=q[0]; E[i]=q[2]\n    return s,E\nd=np.load(%r); L,T=P.Lenses().add(P.hole((0,0,0),1.,(0,0,%r))).arrays(); s,E=f(np.array([%r,0.,0.]),d.reshape(-1,3).copy(),L,T,P.FAST); np.savez(%r,s=s,E=E)" % (old, old + '/d.npy', a, rho, old + '/o.npz')
        subprocess.run([sys.executable, '-c', code], check=True); z = np.load(old + '/o.npz'); st, D, _ = T.sky(r, t, d, a); row = []
        for nm, so, E in (('Before', z['s'].reshape(st.shape), z['E'].reshape(d.shape)), ('After', *O.hole_sky(r, t, d, a)[:2])): e = np.where((st == 0) & (so == 0), S.angle(D, E), np.nan) / S.PIX; row.append(S.label(S.key(S.error_map(np.nan_to_num(e), st != 0, st != so)), '%s the repair' % nm, tx[0].upper() + tx[1:] + '\n' + etext(e) + '. Wrong fate %d' % (st != so).sum()))
        rows.append(row)
    S.sheet(out + '/joins-before-after.png', rows)


if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in sys.argv[2:]: globals()[n](sys.argv[1])
