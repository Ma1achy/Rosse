"""impact.py: the day the stone fell, 66.04 million years ago, seen from anywhere at any time after it. No gore: light, ground, water, ash, dark years.
usage: python3 impact.py table | test | orbit OUT.png | ground DAY.raw GLOW.raw OUT.raw SECONDS AZ   (GLOW: the same view with only the second sun of the plume; see impact.sh)
What is thrown out flies as free balls round a round Earth without air (after ../../../docs/objects/dinosaurs-sources.md S31 to S34); the plume is drawn as the light of hot droplets, its warmth in time is a guess (OURS)."""
import math, sys
import numpy as np
R = 6371e3; GM = 3.986e14; E0 = .5 * 2700 * 4 / 3 * math.pi * 6000**3 * 20000**2  # 12 km across, 20 km/s: PRIOR, printed ranges 1e23 to 6e23 J
SITE = (21.3, -89.5); HELL = (47.0, -107.0); FAR = 3100e3  # today's places; the way between them has changed by a few hundred km at most (PRIOR)
def fly(v, up, t, n=240):
    """Balls thrown from the ground at speed v, angle up. Height and angle round the Earth at time t; those that came down stay where they fell. Returns r, th, down."""
    v, up = np.broadcast_arrays(np.asarray(v, float), np.asarray(up, float)); x = np.zeros(v.shape); y = np.full(v.shape, R); vx = v * np.cos(up); vy = v * np.sin(up); dt = t / n; down = np.zeros(v.shape, bool); td = np.full(v.shape, np.inf)
    for k in range(n):
        r3 = (x * x + y * y)**1.5; ax, ay = -GM * x / r3, -GM * y / r3; hx, hy = vx + ax * dt / 2, vy + ay * dt / 2; nx, ny = x + hx * dt, y + hy * dt; q = (nx * nx + ny * ny)**1.5; nvx, nvy = hx - GM * nx / q * dt / 2, hy - GM * ny / q * dt / 2
        hit = ~down & (np.hypot(nx, ny) < R) & (k > 0); td[hit] = (k + 1) * dt; go = ~down & ~hit; x, y, vx, vy = (np.where(go | hit, a, b) for a, b in ((nx, x), (ny, y), (nvx, vx), (nvy, vy))); down |= hit
    return np.hypot(x, y), np.arctan2(x, y), td
def flight(d, up=math.radians(45)):
    """Seconds and speed for a ball to fall at distance d."""
    lo, hi = 100., 11000.
    for _ in range(40):
        v = (lo + hi) / 2; e = v * v / 2 - GM / R; L = R * v * math.cos(up); a = -GM / 2 / e; ec = math.sqrt(max(0, 1 + 2 * e * L * L / GM**2)); th = 2 * (math.pi - math.acos(max(-1, min(1, (L * L / GM / R - 1) / ec)))) if ec > 1e-9 else math.pi
        if th * R < d: lo = v
        else: hi = v
    E = 2 * math.atan2(math.sqrt(1 - ec) * math.sin(th / 4 + 0) , 1); f = math.pi - th / 2; Ea = 2 * math.atan(math.sqrt((1 - ec) / (1 + ec)) * math.tan(f / 2)); M = Ea - ec * math.sin(Ea); return 2 * (math.pi - M) * math.sqrt(a**3 / GM), v
def hidden(d): return R * (1 / math.cos(d / R) - 1) if d / R < math.pi / 2 else math.inf  # height that the round Earth hides at distance d
def rise(h, v=11000.):  # seconds until the head of the plume stands h high
    r, u, t = R, v, 0.
    while r - R < h: u -= GM / r**2 * .5; r += u * .5; t += .5; assert u > 0 and t < 1e5
    return t
def light(years):  # share of daylight at the ground. Dust, soot and sulphur: all but dark for a year and more, back after ten (S33, OURS between)
    return math.exp(-7 * math.exp(-max(0., years - .02) / 2.)) if years > .001 else 1.
def cold(years): return -15 * min(1, years / .5) * math.exp(-max(0, years - 2) / 6)
def when(s): return f'{s:.0f} s' if s < 100 else f'{s/60:.0f} min' if s < 7200 else f'{s/3600:.1f} h'
def table():
    print(f'Energy {E0:.1e} J, {E0/4.184e15:.1e} megatons.\n\n| Distance, km | Hidden below the horizon, km | Plume stands above it after | Ground shakes (P; S; long waves) | First glass beads fall after | Their speed, km/s | Air wave after | What a visitor meets |\n|---|---|---|---|---|---|---|---|')
    for d, w in ((500, 'light as many suns, then the ground wave; nobody should stand here'), (1500, 'sea withdraws and comes back as walls over 100 m on open coasts'), (3100, 'Hell Creek: the plume a second sunrise in the south-east; river water swings to and fro 10 m high; beads of glass; sky glows'), (6000, 'nothing of the plume itself; the sky glows after the best part of an hour'), (15000, 'a red glow in the whole sky, then night at noon')):
        t, v = flight(d * 1e3); h = hidden(d * 1e3); print(f'| {d} | {h/1e3:.0f} | {when(rise(h)) if h < 6e7 and 11000**2/2 - GM/R + GM/(R+h) > 0 else "never"} | {when(d/8.5)}; {when(d/4.8)}; {when(d/3.6)} | {when(t)} | {v/1e3:.1f} | {when(d*1e3/320)} | {w} |')
    print('\n| Time after | Share of daylight at the ground | Change of warmth, K |\n|---|---|---|'); [print(f'| {n} | {light(y):.1g} | {cold(y):.0f} |') for n, y in (('1 week', .02), ('6 months', .5), ('1 year', 1), ('2 years', 2), ('4 years', 4), ('8 years', 8), ('15 years', 15), ('30 years', 30))]
def test():
    t, v = flight(1000e3); assert abs(v**2 / 9.81 - 1000e3) / 1000e3 < .12 and 430 < t < 560, (t, v); th = fly(np.array([v]), np.array([math.pi / 4]), t * 1.3)[1][0] * R; assert abs(th - 1000e3) < 2e4, th
    assert abs(hidden(3100e3) - 835e3) < 15e3 and 70 < rise(835e3) < 130; assert light(0) == 1 and light(1) < .02 and light(15) > .98 and abs(cold(30)) < .3 ; r, th, _ = fly(np.array([11300.]), np.array([math.pi / 2]), 3e4, 4000); assert r[0] > 1e8  # above the speed of no return
    print('ok')
def cloud(t, n, seed=66):
    """What hangs in the sky t seconds after: places round the site (east, north, up, m from the Earth's middle, site on +z), mass share, warmth K, and whether it still flies."""
    g = np.random.default_rng(seed); m = n // 3; ray = g.random(40) * 2 * math.pi; w = g.random(40)**2
    az = np.concatenate([g.random(m) * 2 * math.pi, ray[g.integers(0, 40, n - m)] + g.normal(0, .045, n - m)]); hot = np.arange(n) < m
    v = np.where(hot, 3500 + 8200 * g.random(n)**.75, 2200 + 7800 * g.random(n)**1.9); up = np.where(hot, np.radians(90 - np.abs(g.normal(0, 21, n))), np.radians(g.normal(51, 6, n))); r, th, td = fly(v, np.clip(up, .3, math.pi / 2), t)
    ms = np.where(hot, 1.0, w[g.integers(0, 40, n)] * 0 + .55); T = np.where(hot, 3400 * (1 + t / 150)**-.42, 2300 * (1 + t / 90)**-.55); p = np.stack([r * np.sin(th) * np.cos(az), r * np.sin(th) * np.sin(az), r * np.cos(th)], 1); return p, ms, T, ~np.isfinite(td), td
def body(T):  # light of a glowing thing against white daylight at 5800 K: red, green, blue, relative to the sun's own face
    l = np.array([.61, .55, .465]) * 1e-6; k = .014388; T = np.asarray(T)[..., None]; return (np.exp(k / l / 5800) - 1) / (np.exp(k / l / T) - 1)
def ground(day, glow, out, t, az):
    """The plume in the sky of a finished view, behind everything that stands (by the depth the tracer wrote)."""
    b = open(day, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); a = np.frombuffer(b[44:], '<f4').reshape(h, w, 4).copy(); q = np.frombuffer(open(glow, 'rb').read()[44:], '<f4').reshape(h, w, 4); view = {k: [float(x) for x in v.split()] for k, v in (s.split(' ', 1) for s in open(day.rsplit('/', 1)[0] + '/view.txt').read().splitlines() if ' ' in s)}
    e, k = np.array(view['eye']), np.array(view['look']); f = k - e; f /= np.linalg.norm(f); s = np.cross(f, [0, 0, 1]); s /= np.linalg.norm(s); u = np.cross(s, f); tan = math.tan(math.radians(view['fov'][0]) / 2)
    p, ms, T, fly_, _ = cloud(t, 2400000); A = math.radians(az); th = FAR / R
    # from the frame of the site (its +x points on along the great circle, away from the watcher) to the watcher's: ahead, left, up
    zc = p[:, 2] * math.cos(th) - (-p[:, 0]) * -math.sin(th) * -1; X = p[:, 0]; Z = p[:, 2]; ahead = Z * math.sin(th) + X * math.cos(th); upw = Z * math.cos(th) - X * math.sin(th) - R; left = p[:, 1]; del zc
    dirs = ahead[:, None] * np.array([math.cos(A), math.sin(A), 0]) + left[:, None] * np.array([-math.sin(A), math.cos(A), 0]) + upw[:, None] * np.array([0, 0, 1.]); D = np.linalg.norm(dirs, axis=1); ok = fly_ & (upw > 0) & (dirs @ f > 0); d = dirs[ok]; c = d @ f; px = ((d @ s) / c / tan + 1) * w / 2; py = (h / 2 - (d @ u) / c / tan * w / 2)
    from scipy.ndimage import gaussian_filter
    col = np.zeros((h, w)); em = np.zeros((h, w, 3)); I = (px >= 0) & (px < w) & (py >= 0) & (py < h); ix, iy = px[I].astype(int), py[I].astype(int); m = ms[ok][I]; B = body(T[ok][I]); np.add.at(col, (iy, ix), m); [np.add.at(em[..., j], (iy, ix), m * B[:, j]) for j in range(3)]
    q0 = w / 1600; fine = lambda x: .40 * gaussian_filter(x, 7 * q0) + .35 * gaussian_filter(x, 18 * q0) + .25 * gaussian_filter(x, 50 * q0)
    col = fine(col); em = np.stack([fine(em[..., j]) for j in range(3)], -1); src = em / np.maximum(col, 1e-9)[..., None]; tau = col / np.percentile(col[col > 1e-3], 90) * 2.4; tau *= rag(h, w, f, s, u, tan); cover = (1 - np.exp(-tau))[..., None]
    yy, xx = np.mgrid[0:h, 0:w]; V = f + ((xx + .5) / w * 2 - 1)[..., None] * tan * s + ((h / 2 - yy - .5) / (w / 2))[..., None] * tan * u; el = np.arcsin(V[..., 2] / np.linalg.norm(V, axis=-1)); el = np.maximum(el, 0); mass = 1 / (np.sin(el) + .15 * (np.degrees(el) + 3.9)**-1.253); veil = np.exp(-mass[..., None] * np.array([.055, .11, .21])); sky = a[..., 3] > 4000
    sunface = np.mean(np.frombuffer(b[8:20], '<f4')) / 6.8e-5 if np.mean(np.frombuffer(b[8:20], '<f4')) > 0 else 1e4; add = .30 * sunface * src * cover * veil  # .30: a third of the front shows hot droplets, the rest is their own cooled dust (OURS)
    a[..., :3] += q[..., :3]; a[..., :3] = np.where(sky[..., None], a[..., :3] * (1 - .8 * cover * veil) + add, a[..., :3]); open(out, 'wb').write(b[:44] + a.astype('<f4').tobytes()); print('brightest', add.max() / a[..., :3][sky].mean(), 'highest', math.degrees(el[(cover[..., 0] > .3)].max()) if (cover[..., 0] > .3).any() else 0)
def rag(h, w, f, s, u, tan):  # billows: noise in angle round the foot of the plume and in height, so columns rise and fan out (OURS)
    from scipy.ndimage import map_coordinates
    yy, xx = np.mgrid[0:h, 0:w]; X = ((xx + .5) / w * 2 - 1) * tan; Y = (h / 2 - yy) / (w / 2) * tan + math.asin(f[2]); a = np.arctan2(X, np.maximum(Y, 0) + .10); d = np.hypot(X, Y + .1); g = np.random.default_rng(66); o = 0
    for k, amp in ((5, .9), (9, .7), (18, .45), (36, .25), (72, .12)): N = g.normal(size=(k * 2 + 4, k * 2 + 4)); o = o + amp * map_coordinates(N, [(a / math.pi + .5) * k * 2, np.clip(d, 0, 1.2) / 1.2 * k * .9], order=3, mode='nearest')
    return np.exp(1.15 * o)
LAND = [  # the land 66 million years ago as rough outlines, degrees: a sketch after common reconstructions (PRIOR), good enough for one look from orbit
 [(72, -120), (75, -90), (70, -60), (58, -58), (47, -58), (40, -70), (32, -77), (30, -84), (33, -90), (36, -91), (33, -97), (28, -100), (20, -99), (15, -95), (14, -99), (22, -108), (32, -118), (45, -126), (58, -135), (66, -150)], [(10, -78), (8, -62), (3, -50), (-6, -34), (-20, -38), (-35, -52), (-52, -66), (-55, -72), (-40, -76), (-18, -74), (-4, -82)],
 [(33, -12), (35, 8), (30, 28), (12, 40), (2, 44), (-14, 38), (-30, 28), (-38, 16), (-26, 10), (-8, 8), (2, 5), (3, -9), (14, -20)], [(78, -50), (80, -25), (72, -18), (62, -38), (62, -50)], [(62, 0), (60, 20), (50, 15), (42, -8), (52, -5)]]
def orbit(path, W=1000):
    from PIL import Image, ImageDraw
    from scipy.ndimage import gaussian_filter, zoom, map_coordinates
    g = np.random.default_rng(7); lw, lh = 2400, 1200; im = Image.new('L', (lw, lh)); d = ImageDraw.Draw(im); [d.polygon([((lo + 180) / 360 * lw, (90 - la) / 180 * lh) for la, lo in p], fill=255) for p in LAND]; land = gaussian_filter(np.asarray(im, float) / 255, 7)
    def grain(k, s): q = np.random.default_rng(s).normal(size=(max(2, k // 2) + 2, k)); q = np.concatenate([q, q[:, :4]], 1); z = zoom(q, (lh / (q.shape[0] - 1) * 1.02, lw / k), order=3)[:lh, :lw]; return z
    fr = sum(grain(k, 9 + k) * k**-.72 for k in (12, 24, 48, 96, 192, 384)); fr /= fr.std(); land = land + .10 * fr > .5; cl = sum(grain(k, 90 + k) * k**-.62 for k in (9, 18, 36, 72, 144, 288, 576)); cl /= cl.std(); lat = np.radians(np.linspace(90, -90, lh))[:, None]; cl = cl + .5 * np.cos(6 * lat) - .1
    out = []; thick = 0
    for t, name in ((200, '3 minutes'), (1500, '25 minutes'), (14400, '4 hours')):
        c0 = np.radians((14, -68)); e = np.array([math.cos(c0[0]) * math.cos(c0[1]), math.cos(c0[0]) * math.sin(c0[1]), math.sin(c0[0])]); dist = 4.3; s = np.cross([0, 0, 1], e); s /= np.linalg.norm(s); u = np.cross(e, s); yy, xx = np.mgrid[0:W, 0:W]; k = .33; V = -e + ((xx + .5) / W * 2 - 1)[..., None] * k * s + (1 - (yy + .5) / W * 2)[..., None] * k * u; V /= np.linalg.norm(V, axis=-1, keepdims=True); O = e * dist; b = V @ O; disc = b * b - dist**2 + 1; hit = disc > 0; tt = -b - np.sqrt(np.maximum(disc, 0)); P = O + tt[..., None] * V
        la = np.arcsin(np.clip(P[..., 2], -1, 1)); lo = np.arctan2(P[..., 1], P[..., 0]); co = [(math.pi / 2 - la) / math.pi * (lh - 1), (lo + math.pi) / (2 * math.pi) * (lw - 1)]; get = lambda a: map_coordinates(a.astype(float), co, order=1, mode='nearest'); sun = np.array([math.cos(.12) * math.cos(-1.95), math.cos(.12) * math.sin(-1.95), math.sin(.12)]); mu = np.clip(P @ sun, 0, 1)
        L = get(land); F = get(fr); C = np.clip((get(cl) - .25) / 1.1, 0, 1) * .85; base = np.array([.012, .030, .060]) * (1 - L[..., None]) + L[..., None] * (np.array([.040, .058, .020]) + (.018 * F)[..., None] * np.array([1.3, .8, .4])); vz = np.clip(-np.sum(P * V, -1), .03, 1); air = np.array([.020, .045, .105]) * (.55 / vz[..., None])**.8
        site = np.array([math.cos(math.radians(SITE[0])) * math.cos(math.radians(SITE[1])), math.cos(math.radians(SITE[0])) * math.sin(math.radians(SITE[1])), math.sin(math.radians(SITE[0]))]); ang = np.arccos(np.clip(P @ site, -1, 1))
        soot = 1 / (1 + np.exp((ang - min(3.2, .02 + 7800 * max(0, t - 500) / R)) / .10)) * (t > 600) * (.55 + .45 * min(1, t / 9000)); C2 = np.maximum(C, 0); col = base * (1 - C2[..., None]) + C2[..., None] * .55; col = col * (1 - .93 * soot[..., None]) + soot[..., None] * np.array([.050, .040, .032]) * (1 + .35 * F[..., None]); lit = col * mu[..., None]**.9 * 1.0 + air * np.clip(mu + .10, 0, 1)[..., None] * (1 - .6 * soot[..., None]); lit[~hit] = 0
        lim = np.clip((np.sqrt(np.maximum(dist**2 - b * b, 0)) - 1) / .009, 0, 9); lit += (~hit)[..., None] * np.exp(-lim)[..., None] * np.array([.05, .11, .24]) * np.clip((O - b[..., None] * V) @ sun + .15, 0, 1)[..., None]
        p, ms, T, up, td = cloud(t, 1500000); E1 = np.cross([0, 0, 1], site); E1 /= np.linalg.norm(E1); N1 = np.cross(site, E1); Q = (p[:, :1] * E1 + p[:, 1:2] * N1 + p[:, 2:] * site) / R; rel = Q - O; z = -(rel @ e); px = ((rel @ s) / z / k + 1) * W / 2; py = (1 - (rel @ u) / z / k) * W / 2; Vq = rel / np.linalg.norm(rel, axis=1)[:, None]; bq = Vq @ O; dq = bq * bq - dist**2 + 1; behind = (dq > 0) & (np.linalg.norm(rel, axis=1) > -bq); re = ~up & (t - td < 420) & (p[:, 2] / R < np.cos(.12))
        def lay(I, wgt): a = np.zeros((W, W)); J = I & (px >= 0) & (px < W) & (py >= 0) & (py < W) & ~behind; np.add.at(a, (py[J].astype(int), px[J].astype(int)), wgt[J]); return .55 * gaussian_filter(a, 1.6) + .3 * gaussian_filter(a, 5) + .15 * gaussian_filter(a, 14)
        a = lay(up, ms); thick = thick or np.percentile(a[a > a.max() * 1e-3], 60); tau = a / thick * 1.6; dust = 1 - np.exp(-tau); hotT = lay(up, ms * T) / np.maximum(a, 1e-9); glow = body(np.clip(hotT, 600, 6000)) * dust[..., None] * 34 * math.exp(-t / 900); lit = lit * (1 - .8 * dust[..., None]) + dust[..., None] * np.array([.16, .13, .105]) * .9 + glow; r = gaussian_filter(lay(re, ms), 3 + 15 * min(1, t / 9000)); lit += (r / max(1e-6, r.max()) * min(1, 1.6 * math.exp(-t / 7000)))[..., None] * np.array([1.5, .34, .06]) * 1.1 * (t > 400)
        core = np.exp(-(ang / .035)**2) * hit; lit += core[..., None] * np.array([1.6, .55, .16]) * 2.2 * math.exp(-t / 5000); x = lit * 6.2; x = x * (1 + x / 9) / (1 + x); out.append((np.clip(x, 0, 1)**(1 / 2.2) * 255).astype(np.uint8))
    o = Image.fromarray(np.concatenate(out, 1)); o.save(path)
if __name__ == '__main__':
    a = sys.argv[1:]
    {'table': table, 'test': test, 'orbit': lambda: orbit(a[1]), 'ground': lambda: ground(a[1], a[2], a[3], float(a[4]), float(a[5]))}[a[0]]()
