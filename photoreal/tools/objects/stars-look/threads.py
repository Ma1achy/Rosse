"""Curves that carry gas, as functions of (star, seed, time): loop bundles, flare arcades, spicules, the twisted rope of an ejection.

Each maker returns (vertices per curve, array [curve, point, 4 + channels]); `draw` lays them down through threads.h. Emission per band uses
the same response curves as the marched corona, so both parts share one unit.
"""
import numpy as np
from look import *

RC = np.array([4.85, 5.88, 6.17, 6.28, 6.90]); RW = np.array([.20, .13, .13, .12, .15]); RA = np.array([2.2, 3.0, 1.0, .6, .055])      # corona.h


def respond(T, em): l = np.log10(np.maximum(T, 1e4))[..., None]; return em[..., None] * RA * np.exp(-.5 * ((l - RC) / RW)**2)


SHARE = 1.          # below 1 (the cheap setting): where threads are thinner than half a pixel, this share of them carries the light of all


def draw(cam, v, ball=1., axes=None, blur=.72):
    """Column of every channel. v: [curves, points, 4 + channels] or a list of such arrays."""
    if SHARE < 1 and len(v) > 50:
        d = np.linalg.norm(v[:, :, :3] - cam.eye, axis=-1); wide = float(np.median(v[..., 3] / d) / cam.pix)
        if wide < .8: k = np.floor(np.arange(len(v)) * SHARE); keep = np.diff(k, prepend=-1) > 0; f = v[..., 4:].sum((0, 1)) / np.maximum(v[keep][..., 4:].sum((0, 1)), 1e-30); v = v[keep].copy(); v[..., 4:] *= f
        if np.median(np.linalg.norm(np.diff(v[..., :3], axis=1), axis=-1) / d[0].min()) / cam.pix < 2.5: v = v[:, ::2]
    n, m, c = v.shape; o = np.zeros((cam.h, cam.w, c - 4), np.float32); a = arr(v.reshape(-1, c)); st = (ct.c_int * (n + 1))(*range(0, n * m + 1, m))
    LIB.threads(ct.byref(cam.c), n, st, c - 4, a[1], f32(ball), arr(axes)[1] if axes is not None else None, f32(blur), o.ctypes.data_as(fp)); return o


def lines(L, p, m=96):
    p = np.asarray(p, float); o = np.zeros((len(p), m, 3), np.float32); i = np.zeros((len(p), 4), np.float32); LIB.lines_at(ct.byref(L.c), len(p), arr(p)[1], m, o.ctypes.data_as(fp), i.ctypes.data_as(fp)); return o.astype(float), i.astype(float)


def field(L, p): o = np.zeros((len(p), 3), np.float32); LIB.field_at(ct.byref(L.c), len(p), arr(p)[1], o.ctypes.data_as(fp)); return o.astype(float)
def network(L, p, sharp=.2): o = np.zeros(len(p), np.float32); LIB.sample_network(ct.byref(L.c), len(p), arr(p)[1], f32(sharp), o.ctypes.data_as(fp)); return o


def wave(g, n, m, k):
    """Smooth random curves on [0, 1], unit variance: n curves, m points, about k bends."""
    x = np.linspace(0, 1, m); o = np.zeros((n, m))
    for j in range(1, k + 1): o += (g.normal(size=(n, 1)) * np.cos(np.pi * j * x) + g.normal(size=(n, 1)) * np.sin(np.pi * j * x)) / j**.7
    return o / np.sqrt(sum(j**-1.4 for j in range(1, k + 1)))


def loop_frame(P):
    """Two directions across each curve that never flip: the loop's own plane normal, and across it."""
    n = unit(np.cross(P[:, -1] - P[:, 0], P[:, P.shape[1] // 2] - P[:, 0]) + 1e-9)[:, None]; tan = np.gradient(P, axis=1); a = unit(np.cross(np.broadcast_to(n, P.shape), tan)); return np.broadcast_to(n, P.shape), a


def tangent_frame(m): e = unit(np.cross(np.where(np.abs(m[..., 2:]) < .9, [0., 0, 1], [1., 0, 0]), m)); return e, np.cross(m, e)


def bundles(L, mid, ax, sep, n=130, per=26, m=96, seed=0, spread=1.0, thin=.17, storm=1., warm=.5):
    """Loops as bundles of thin threads. Feet are drawn from strong field outside the umbrae; the field line decides where the other foot is, so
    it always lies in the opposite polarity. A bundle's threads are neighbouring lines, held to a nearly constant width as seen by TRACE and Hi-C.
    Gas: each bundle is heated in bursts, each thread a little earlier or later. It fills from the feet, cools through the bands and drains."""
    g = np.random.default_rng([L.star.seed, 77, seed]); mm = L.c.mm; bp = L.c.bpeak; b = np.cross(mid, ax); feet = []
    while len(feet) < n:
        r = unit(mid + sep * spread * (g.normal(0, .55, (400, 1)) * ax + g.normal(0, .42, (400, 1)) * b)); z = np.abs(np.sum(field(L, r) * r, 1)); p = np.clip((z - 40) / 300, 0, 1) * np.clip((.62 * bp - z) / (.2 * bp), .04, 1); feet += list(r[g.random(400) < p * .5])
    feet = np.array(feet[:n]); rad = np.exp(g.normal(np.log(1.25), .5, n)) / mm; e, f = tangent_frame(feet); num = np.clip(g.poisson(per, n), 6, 3 * per); own = np.repeat(np.arange(n), num); q = g.normal(0, .62, (len(own), 2)); q[::1] += .0
    start = np.concatenate([feet, unit(feet[own] + rad[own, None] * (q[:, :1] * e[own] + q[:, 1:] * f[own]))]) * 1.0004; P, I = lines(L, start, m); A, IA, P, I = P[:n], I[:n], P[n:], I[n:]
    flip = np.sum((P[:, 0] - A[own, 0])**2, 1) + np.sum((P[:, -1] - A[own, -1])**2, 1) > np.sum((P[:, 0] - A[own, -1])**2, 1) + np.sum((P[:, -1] - A[own, 0])**2, 1); P[flip] = P[flip, ::-1]
    open_ = IA[:, 1] > .5; ln = IA[:, 0]; ok = (I[:, 1] == IA[own, 1]) & (np.abs(I[:, 0] / ln[own] - 1) < .45) & (ln[own] * mm > 12)
    D = P - A[own]; w2 = np.sqrt(np.sum(D**2, -1)); rms = np.stack([np.sqrt(np.mean(np.minimum(w2[own == k], 6 * rad[k])**2, 0)) + 1e-9 if (own == k).any() else np.ones(m) for k in range(n)])      # spread of each bundle along its length
    u = np.linspace(0, 1, m); hump = np.sin(np.pi * u)[None]; want = rad[:, None] * .88 * (1 + g.uniform(.15, .9, (n, 1)) * hump); P = A[own] + D * np.minimum(1, want / rms)[own][..., None]
    ok &= np.max(np.linalg.norm(P - A[own], axis=-1), 1) < 6 * rad[own] * 1.8
    # threads wander inside the bundle: braided a little, not parallel wires
    ea, fa = tangent_frame(unit(A)); wob = .16 * rad[own, None] * hump; P = P + (wave(g, len(own), m, 4) * wob)[..., None] * ea[own] + (wave(g, len(own), m, 4) * wob)[..., None] * fa[own]
    h = np.maximum(np.linalg.norm(P, axis=-1) - 1, 0) * mm; lm = ln[own] * mm; t = L.c.t
    # the burst each thread is in, and its age
    hot = g.random(n) > warm; period = np.exp(g.normal(np.log(3.2), .35, n)) * (.6 + ln * mm / 160); ph = g.random(n); clock = (t / period + ph)[own] + g.normal(0, .055, len(own)) - .0; k = np.floor(clock); age = (clock - k) * period[own]
    tc = (.30 + .42 * lm / 100) * np.exp(g.normal(0, .12, len(own))); top = np.where(hot, g.uniform(5e6, 1.1e7, n), g.uniform(1.0e6, 2.4e6, n))[own]; T0 = top / (1 + age / tc)**1.9
    T0 = np.where(hot[own], T0, np.maximum(top * (1 - .45 * (clock - k)), 5e5)); vfill = 330.; half = np.abs(u[None] - .5) * 2                                                       # 0 at the top, 1 at the feet
    s = (1 - half) * lm[:, None] / 2; fill = 1 / (1 + np.exp(np.clip((s - vfill * age[:, None]) / (.10 * lm[:, None] + 2), -40, 40))); late = np.clip((clock - k - .45) / .5, 0, 1)[:, None]; drain = np.exp(-2.6 * late * (1 - half)**1.5) * (1 - .8 * late**3)
    n2 = np.where(hot[own], (T0 / top)**.72, .55 * (1 - .5 * (clock - k)))[:, None]; T = T0[:, None] * (.62 + .38 * (1 - half**3)); Hp = 1.7 * 47 * np.maximum(T0, 4e5)[:, None] / 1e6
    amp = np.exp(g.normal(0, .75, n))[own] * np.exp(g.normal(-.1, .8, len(own))) * storm; lean = np.exp(np.clip(g.normal(0, .55, (n, 1)), -1, 1)[own] * (u[None] - .5) * 2)
    blob = np.exp(.32 * np.sin(2 * np.pi * (s / g.uniform(14, 40, (len(own), 1)) - t * 3600 * .07 / g.uniform(14, 40, (len(own), 1)) + g.random((len(own), 1)))) + .25 * wave(g, len(own), m, 9))
    em = 9.0 * amp[:, None] * n2 * fill * drain * np.exp(-2 * h / Hp) * lean * blob * (60 / np.clip(lm[:, None], 48, 260))**.8 * np.where(open_[own], 1.3, 1.)[:, None]
    # open lines are cool fans: bright at the foot and fading upward
    fan = open_[own][:, None]; so = u[None] * lm[:, None]; T = np.where(fan, 7.6e5 * np.exp(g.normal(0, .10, (len(own), 1))), T); em = np.where(fan, 7 * amp[:, None] * np.exp(-so / g.uniform(16, 60, (len(own), 1))) * blob, em)
    e6 = np.concatenate([respond(T, em), np.zeros((*em.shape, 1))], -1)
    # rain: the coldest threads drop long beads down both legs
    wet = (late[:, 0] > .35) & hot[own] & (g.random(len(own)) < .30) & ~open_[own]; x = s / 5.5 + t * 3600 * .085 / 5.5; bead = np.exp(-((x + 7.3 * np.arange(len(own))[:, None]) % 6.2 - 3.1)**2 / .5) * (half > .12); e6[wet, :, 0] += (3.5 * amp[:, None] * bead)[wet]; e6[wet, :, 5] += (.5 * amp[:, None] * bead)[wet]
    e6 *= (np.clip(h / 1.3, 0, 1)**.7)[..., None]; wid = np.broadcast_to((thin * np.exp(g.normal(0, .22, len(own))) / mm)[:, None] * (1 + .25 * hump), h.shape)
    return np.concatenate([P, wid[..., None], e6], -1)[ok]


def warm_loops(L, pairs, n=60, per=16, m=120, seed=0, tmax=(2.2e6, 9e6), wide=.055, open_share=.03):
    """Steady loops for an active star seen whole. Temperature runs along each loop as a static loop's does, T = Tmax (4 u (1 - u))^(2/7), at even pressure, so density goes as 1/T:
    the top glows in the hottest band, the legs in the cooler ones, and the light dies in the last few thousand km above two feet of opposite field. `wide`: thread half-width in Mm of the Sun's scale."""
    g = np.random.default_rng([L.star.seed, 83, seed]); mm = L.c.mm; out = []
    for i, p in enumerate(pairs):
        mid = unit(p.plus + p.minus); s = np.linalg.norm(p.plus - p.minus); ax = unit(p.plus - p.minus); b = np.cross(mid, ax); k = int(np.clip(n * s / .35, 8, 2 * n)); r = unit(mid + s * (g.normal(0, .55, (k * 8, 1)) * ax + g.normal(0, .5, (k * 8, 1)) * b)); z = np.abs(np.sum(field(L, r) * r, 1)); r = r[(z > 80) & (g.random(len(z)) < np.clip(z / 900, .1, 1))][:k * 2]
        if not len(r): continue
        P, I = lines(L, r * 1.0004, m); ok = (I[:, 1] < .5) & (I[:, 0] > .05) & (I[:, 0] < 2.2) & (I[:, 2] * I[:, 3] < 0); P, I = P[ok][:k], I[ok][:k]; c = len(P)
        if not c: continue
        own = np.repeat(np.arange(c), per); N = len(own); u = np.linspace(0, 1, m)[None]; hump = np.sin(np.pi * u); ea, fa = loop_frame(P); R = .020 * np.sqrt(I[:, 0] / .5) * np.exp(g.normal(0, .4, c)); a = g.normal(0, .55, (N, 2)); wob = [(a[:, j:j + 1] + .18 * wave(g, N, m, 3) * hump) * R[own, None] * (.40 + .9 * hump) for j in (0, 1)]; V_ = P[own] + wob[0][..., None] * ea[own] + wob[1][..., None] * fa[own]; rv = np.linalg.norm(V_, axis=-1, keepdims=True); V_ = V_ / rv * np.maximum(1, hump[..., None] * rv + (1 - hump[..., None]) * np.linalg.norm(P[own], axis=-1, keepdims=True))      # every thread ends on the surface, not only the middle one
       
        hot = np.exp(g.uniform(np.log(tmax[0]), np.log(tmax[1]), c))[own, None] * np.exp(g.normal(0, .12, (N, 1))); q = np.clip(4 * u * (1 - u), 2e-4, 1); T = np.maximum(hot * q**(2 / 7), 2e4); press = np.exp(g.normal(0, .8, c))[own, None] * np.exp(g.normal(-.2, .6, (N, 1))) * (I[own, 0][:, None] / .4)**-.8; h = np.maximum(np.linalg.norm(V_, axis=-1) - 1, 0)
        em = press * (3e6 / T)**2 * np.exp(-h * mm / (47 * hot / 1e6) * L.star.radius**-1 * 0 - h / .55) * np.exp(.25 * wave(g, N, m, 6)); e6 = np.concatenate([respond(T, em), np.zeros((N, m, 1))], -1); wid = np.broadcast_to(wide * .02 * np.exp(g.normal(0, .3, (N, 1))), h.shape); out.append(np.concatenate([V_, wid[..., None], e6], -1))
    return np.concatenate(out) if out else np.zeros((0, m, 10))


def fans(L, mid, ax, sep, per=14, m=48, seed=0):
    """Wide soft fans at the edges of a region: long lines, cool, bright at the foot and fading over 50-150 Mm. Each fan is one patch of field; its threads spread with it, so it is a brush, not a wire."""
    g = np.random.default_rng([L.star.seed, 81, seed]); mm = L.c.mm; b = np.cross(mid, ax); n = int(np.clip(90 * sep / .1, 14, 130)); r = unit(mid + sep * (g.normal(0, .62, (n * 6, 1)) * ax + g.normal(0, .55, (n * 6, 1)) * b)); z = np.abs(np.sum(field(L, r) * r, 1)); r = r[(z > 60) & (z < 1500)][:n]
    if not len(r): return np.zeros((0, m, 10))
    P, I = lines(L, r * 1.0004, 24); ok = I[:, 0] * mm > 70; r = r[ok]
    if not len(r): return np.zeros((0, m, 10))
    own = np.repeat(np.arange(len(r)), per); e, f = tangent_frame(r); size = np.exp(g.normal(np.log(2.6), .4, len(r)))[own, None] / mm; q = g.normal(0, .5, (len(own), 2)); s0 = unit(r[own] + size * (q[:, :1] * e[own] + q[:, 1:] * f[own])); P, I = lines(L, s0 * 1.0004, 160); ln = I[:, 0] * mm; ok = ln > 60; P, own, ln, s0 = P[ok], own[ok], ln[ok], s0[ok]; N = len(P)
    if not N: return np.zeros((0, m, 10))
    back = np.sum((P[:, 0] - s0)**2, 1) > np.sum((P[:, -1] - s0)**2, 1); P[back] = P[back, ::-1]; far = np.exp(g.normal(np.log(42), .45, len(r)))[own]; reach = np.minimum(3.2 * far, .97 * ln); x = np.linspace(0, 1, m)[None]**1.3 * reach[:, None]; j = np.clip(x / ln[:, None] * 159, 0, 158.99); i = j.astype(int); w = (j - i)[..., None]; k = np.arange(N)[:, None]; P = P[k, i] * (1 - w) + P[k, i + 1] * w
    h = np.maximum(np.linalg.norm(P, axis=-1) - 1, 0) * mm; T = np.exp(g.normal(np.log(8.2e5), .08, len(r)))[own, None] * np.ones_like(h); wid = (.30 + .012 * x) * np.exp(g.normal(0, .3, (N, 1))) / mm; em = 1.7 * np.exp(g.normal(-.3, .7, len(r)))[own, None] * np.exp(g.normal(0, .5, (N, 1))) * np.exp(-x / far[:, None]) * np.clip(h / 1.3, 0, 1)**.7 * (.3 * np.exp(g.normal(0, .3, (N, 1))) / (wid * mm))**1.2 * np.clip((1 - x / reach[:, None]) / .35, 0, 1)
    return np.concatenate([P, wid[..., None], respond(T, em), np.zeros((*em.shape, 1))], -1)


def links(L, pairs, per=30, m=110, seed=0):
    """Long faint loops that join neighbouring regions, over the equator too: lines leaving the outskirts of one region and landing near another."""
    g = np.random.default_rng([L.star.seed, 82, seed]); mm = L.c.mm; C = np.array([unit(p.plus + p.minus) for p in pairs]); S = np.array([np.linalg.norm(p.plus - p.minus) for p in pairs]); k = g.choice(len(C), 5000, p=S / S.sum()); e, f = tangent_frame(C[k]); q = g.normal(0, .9, (5000, 2)) * S[k, None]; r = unit(C[k] + q[:, :1] * e + q[:, 1:] * f)
    P, I = lines(L, r * 1.0004, m); ends = [P[:, 0], P[:, -1]]; near = [np.argmin(((x[:, None] - C[None])**2).sum(-1) / S[None]**2, 1) for x in ends]; dist = [np.sqrt(((x - C[n])**2).sum(-1)) / S[n] for x, n in zip(ends, near)]; ok = (I[:, 1] < .5) & (near[0] != near[1]) & (np.maximum(*dist) < 2.2) & (I[:, 0] > .18); P, I = P[ok][:140], I[ok][:140]; n = len(P)
    if not n: return np.zeros((0, m, 10))
    own = np.repeat(np.arange(n), per); u = np.linspace(0, 1, m)[None]; ea, fa = loop_frame(P); R = np.exp(g.normal(np.log(3.0), .5, n))[own, None] / mm; hump = np.sin(np.pi * u); a = g.normal(0, .5, (len(own), 2)); wob = [(a[:, i:i + 1] + .22 * wave(g, len(own), m, 3)) * R * (.35 + 1.1 * hump) for i in (0, 1)]; V_ = P[own] + wob[0][..., None] * ea[own] + wob[1][..., None] * fa[own]
    h = np.maximum(np.linalg.norm(V_, axis=-1) - 1, 0) * mm; T0 = np.exp(g.normal(np.log(1.15e6), .22, n))[own, None]; half = np.abs(u - .5) * 2; T = T0 * (.60 + .40 * (1 - half**4)); em = .20 * np.exp(g.normal(0, .8, n))[own, None] * np.exp(g.normal(-.2, .6, (len(own), 1)) + .35 * wave(g, len(own), m, 6)) * np.exp(-h / (47 * T0 / 1e6) / 1.6) * np.clip(h / 2, 0, 1); wid = np.broadcast_to(.34 * np.exp(g.normal(0, .3, (len(own), 1))) / mm, h.shape); return np.concatenate([V_, wid[..., None], respond(T, em), np.zeros((*em.shape, 1))], -1)


FINE = .040           # Mm, 1/e half-width of a flare loop: 67 km across at half depth (measured mean 48 km, least 21: 2508.05875)


def arcade(L, m=80, n=11000, seed=0):
    """Post-flare loops and the feet of the newest ones. Lines close in order of length; each is filled from its feet, glows hot at the top, cools
    through the bands and rains out. Clumped along the ribbon, since reconnection comes in patches."""
    c = np.array(L.c.flare[:3]); t0, size, st = L.c.flare[3:6]; dt = L.c.t - t0; g = np.random.default_rng([L.star.seed, 78, seed]); mm = L.c.mm; e, f = tangent_frame(c); r = unit(c + size * 1.0 * (g.normal(0, .8, (n * 5, 1)) * e + g.normal(0, .8, (n * 5, 1)) * f)); z = np.sum(field(L, r) * r, 1); r = r[z > 60][:n]; P, I = lines(L, r * 1.0004, m)
    ok = (I[:, 1] < .5) & (I[:, 0] < size * 1.9) & (I[:, 0] * mm > 7) & (I[:, 3] < -40); P, I, r = P[ok], I[ok], r[ok]; N = len(P); ln = I[:, 0]
    # patches: a slow random function of place along the ribbon, one clock each
    k = unit(g.normal(size=(5, 3))); ph = g.random(5) * 6.28; w = np.sin((r @ k.T) * mm / 5.5 * 2 + ph).sum(1) / 1.6; w2 = np.sin((r @ unit(g.normal(size=(5, 3))).T) * mm / 1.7 * 2 + ph).sum(1) / 1.6
    x = np.clip((ln / size - .30) / 1.10, 0, .985); tr = -.35 * np.log(1 - x) * np.exp(.10 * w + .06 * w2 + g.normal(0, .04, N)); age = dt - tr; ok = age > 0; P, ln, age, w, w2 = P[ok], ln[ok], age[ok], w[ok], w2[ok]; N = len(P)
    if not N: return np.zeros((0, m, 10))
    u = np.linspace(0, 1, m); half = np.abs(u[None] - .5) * 2; lm = ln[:, None] * mm; s = (1 - half) * lm / 2; tc = .17 * np.sqrt(np.clip(ln / size, .15, 2)) * np.exp(.22 * w2 + g.normal(0, .10, N)); T0 = 2.0e7 / (1 + age / tc)**1.75
    fill = 1 / (1 + np.exp(np.clip((s - 900 * age[:, None]) / (.12 * lm), -40, 40))); late = np.clip((age / tc - 4.2) / 3, 0, 1)[:, None]; drain = np.exp(-2.2 * late * (1 - half)) * (1 - .9 * late); T = T0[:, None] * (.6 + .4 * (1 - half**4)); h = np.maximum(np.linalg.norm(P, axis=-1) - 1, 0) * mm
    amp = np.exp(.55 * w + .55 * w2 + g.normal(-.3, .55, N))[:, None] * np.exp(-dt / 5) * st; knot = 1 + 1.1 * np.exp(-(half / .16)**2) * np.exp(-(age[:, None] / tc[:, None] - 1.8)**2 / 5)                                      # bright loop tops
    em = 70 * amp * fill * drain * knot * (T0[:, None] / 2e7 + .12)**.35 * np.exp(-h / (47 * np.maximum(T0[:, None], 2e6) / 1e6)); e6 = np.concatenate([respond(T, em), np.zeros((N, m, 1))], -1)
    cold = T0 < 2.6e5; x = s / 4 + L.c.t * 3600 * .09 / 4 + 5.7 * np.arange(N)[:, None]; bead = np.exp(-(x % 5 - 2.5)**2 / .8); e6[cold, :, 0] += (3 * amp * bead)[cold]; e6[cold, :, 5] += (.4 * amp * bead)[cold]
    young = np.exp(-age / .045)[:, None] * np.exp(-s / 1.3) * amp * 160; e6[..., 0] += young * 1.6; e6[..., 1] += young; e6[..., 2] += .5 * young; e6[..., 3] += .3 * young; e6[..., 5] += .3 * young
    w1 = FINE * np.exp(g.normal(0, .3, N)); e6 *= ((.17 / w1)**2 * 2600 / n * .8)[:, None, None]; wid = np.broadcast_to((w1 / mm)[:, None], h.shape); return np.concatenate([P, wid[..., None], e6], -1)      # same light in more, thinner loops; drawing widens them by the pixel only


def spicules(L, cam, reach=.17, n=None, m=14, seed=0, depth=1.):
    """Jets in bushes along the network. A bush shares a lean and fans outward; heights, ages and widths differ from jet to jet. Channels: optical
    depth of H-alpha and depth times source. Sizes from Pereira et al. 2012 (Hinode): 5.5 Mm high, 300 km wide, 108 s, 13 degrees."""
    k = L.c.spic; mm = L.c.mm / k; g = np.random.default_rng([L.star.seed, 79, seed]); eye = cam.eye; D = np.linalg.norm(eye); near = unit(eye)
    # the strip round the limb that this camera sees
    tan = np.arccos(min(1 / D, 1.)); half = np.arctan(np.hypot(cam.w, cam.h) / 2 * cam.pix); a = cam.f - near * (cam.f @ near); a = unit(a) if np.linalg.norm(a) > 1e-6 else cam.r; b = np.cross(near, a); wide = min(np.pi, 1.3 * half * D if D > 1.6 else 1.3 * half * np.sqrt(max(D * D - 1, 1e-6)) + .03) if half * D < 1 else np.pi
    area = 2 * wide * 2 * reach * np.sin(max(tan, .1) if D > 1.6 else 1.) if D > 1.6 else 2 * wide * 2 * reach; nb = int(min(area * mm * mm / 62 if n is None else n, 60000)); th = tan + g.uniform(-reach, reach, nb * 5); az = g.uniform(-wide, wide, nb * 5)
    if D > 1.6: c = np.cos(th)[:, None] * near + np.sin(th)[:, None] * (np.cos(az)[:, None] * a + np.sin(az)[:, None] * b)
    else: p0 = unit(np.cos(tan) * near + np.sin(tan) * a); e2 = np.cross(p0, b); c = unit(p0 + g.uniform(-reach, reach, nb * 5)[:, None] * e2 + az[:, None] * b)
    c = c[network(L, c, .20) > g.random(len(c)) * 1.05][:nb]; e, f = tangent_frame(c); num = np.clip(np.exp(g.normal(np.log(9), .7, len(c))).astype(int), 2, 40); own = np.repeat(np.arange(len(c)), num); N = len(own)
    lean = g.normal(0, .19, (len(c), 2)) + g.normal(0, .06, 2); q = g.normal(0, 1, (N, 2)); size = np.exp(g.normal(0, .35, len(c)))[own][:, None]; foot = unit(c[own] + 1.5 * size / mm * (q[:, :1] * e[own] + q[:, 1:] * f[own])); d = lean[own] + .10 * q + g.normal(0, .045, (N, 2))
    life = np.exp(g.normal(np.log(.045), .4, N)); ph = L.c.t / life + g.random(N); ph -= np.floor(ph); fall = g.random(N) < .35; grow = np.where(fall, 4 * ph * (1 - ph), np.minimum(1, ph * 1.9)); alive = np.where(fall, 1., np.clip((1 - ph) / .35, 0, 1))
    tall = np.exp(np.clip(g.normal(np.log(4.6), .34, N), 0, np.log(9))) * np.exp(g.normal(0, .22, len(c)))[own] * np.clip(grow, .05, 1); u = np.linspace(0, 1, m)[None]; z = u * tall[:, None]; bend = g.normal(0, .016, (N, 2)); sway = .17 * np.sin(2 * np.pi * (u * .9 + g.random((N, 1)))) * u
    off = [(d[:, j:j + 1] * z + bend[:, j:j + 1] * z**2 + sway * q[:, j:j + 1]) / mm for j in (0, 1)]; P = foot[:, None] * (1 + z / mm)[..., None] + off[0][..., None] * e[own][:, None] + off[1][..., None] * f[own][:, None]
    w0 = np.exp(g.normal(np.log(.125), .28, N))[:, None]; w = w0 * (1.0 - .15 * u) / mm; tau = depth * np.exp(g.normal(0, .7, N))[:, None] * alive[:, None] * (1 - u**2)**1.3 * np.exp(-.13 * z) * .95 / (w0 * 1.77 / mm); src = (.062 + .050 * np.exp(-z / 2.4)) * np.exp(g.normal(0, .34, N) + g.normal(0, .18, len(c))[own])[:, None]
    return np.concatenate([P, w[..., None], tau[..., None], (tau * src)[..., None]], -1)


def rope_threads(R, eye, n=1500, m=260, seed=0, core=1., wisps=1.):
    """Lines of a twisted rope, bright where cool dense gas lies in them. The core is a few tangled strands low in the rope, wound about each other;
    the cavity holds only a sparse net of thin threads that follow the same twist and run down into the legs. Channel: electron-scattering column."""
    g = np.random.default_rng([R.seed, 80, seed]); A = np.ctypeslib.as_array(R.p, (R.n, 8)).astype(float); s0 = A[:, 3]; x = np.linspace(0, 1, m); sv = x * s0[-1]; at = lambda k: np.interp(sv, s0, A[:, k]); c = np.stack([at(i) for i in range(3)], -1); a = at(4); no = unit(np.stack([at(i) for i in (5, 6, 7)], -1)); tan = unit(np.gradient(c, axis=0)); no = unit(no - tan * np.sum(no * tan, -1, keepdims=True)); bi = np.cross(tan, no)
    nc = int(n * .62); K = 9; own = g.integers(0, K, nc); own[: nc // 3] = g.integers(0, 3, nc // 3); ck = wave(g, K, m, 6) * .11; cs = wave(g, K, m, 6) * .11; ph = g.random(K) * 2 * np.pi; rk = g.uniform(.05, .24, K); tw = R.twist * sv
    sag = -.42 + .10 * wave(g, 1, m, 3); ang = ph[:, None] + 1.7 * tw * (1 - rk[:, None]); X = sag + rk[:, None] * np.cos(ang) + ck; Y = rk[:, None] * np.sin(ang) + cs                                                          # strand axes
    sub = g.normal(0, 1, (nc, 2)) * g.uniform(.012, .055, (nc, 1)); sa = 2.4 * tw + g.random((nc, 1)) * 6.28; X1 = X[own] + sub[:, :1] * np.cos(sa) - sub[:, 1:] * np.sin(sa) + .006 * wave(g, nc, m, 7); Y1 = Y[own] + sub[:, :1] * np.sin(sa) + sub[:, 1:] * np.cos(sa) + .006 * wave(g, nc, m, 7)
    patch = np.exp(1.0 * wave(g, K, m, 6))[own] * np.exp(.8 * wave(g, nc, m, 9)); E1 = 3.6 * core * patch * np.exp(g.normal(0, .7, nc))[:, None] * (.18 + .82 * np.exp(-((x - .5) / .30)**2)); W1 = np.full((nc, 1), .0085)
    nw = n - nc; rs = np.sqrt(g.uniform(.05, .85, 26)); own2 = g.integers(0, 26, nw); th0 = (g.random(26) * 6.28)[own2] + g.normal(0, .22, nw); r2 = rs[own2] + g.normal(0, .022, nw); a2 = th0[:, None] + tw * (1.25 - .45 * r2[:, None]**2) + .05 * wave(g, 26, m, 5)[own2]; X2 = r2[:, None] * np.cos(a2) + .008 * wave(g, nw, m, 5); Y2 = r2[:, None] * np.sin(a2) + .008 * wave(g, nw, m, 5)
    E2 = 1.5 * wisps * np.exp(.8 * wave(g, 26, m, 5)[own2] + g.normal(-.3, .8, (nw, 1)) + .35 * wave(g, nw, m, 6)); W2 = np.full((nw, 1), .0075); X, Y, E, W = np.r_[X1, X2], np.r_[Y1, Y2], np.r_[E1, E2], np.r_[W1, W2]
    P = c[None] + (a[:, None] * no)[None] * X[..., None] + (a[:, None] * bi)[None] * Y[..., None]; r = np.linalg.norm(P, axis=-1); los = unit(P - np.asarray(eye)); cs = np.sum(los * P, -1) / r; rr = np.maximum(r, 1.001); bm = np.sqrt(1 - 1 / rr**2); k = 6.652e-25 * .5 * (1 - bm) * ((1 - bm) + bm * .75 * (1 + cs**2)) * 695.7e8
    return np.concatenate([P, np.broadcast_to(W * np.maximum(a, .12), r.shape)[..., None], (E * R.mass / a**2 * k * (r > 1.02))[..., None]], -1)


def over(base, th, on=None):
    """Lay threads of (depth, depth x source) over light: the mean source seen through the summed depth. In front of the disc (on = 1) the
    line forms higher and the same jets are the dark mottles."""
    t = th[..., :1] * (1 if on is None else 1 - .62 * on); x = np.exp(-t); s = th[..., 1:2] / np.maximum(th[..., :1], 1e-6) * (1 if on is None else 1 - .42 * on); return base * x + s * (1 - x)


def limb_share(cam):
    """How far inside the disc each pixel looks: 0 at the limb and beyond, 1 where the line of sight is steeper than about 75 degrees."""
    x = (np.arange(cam.w) + .5 - cam.w / 2) * cam.pix; y = (cam.h / 2 - np.arange(cam.h) - .5) * cam.pix; X, Y = np.meshgrid(x, y); d = unit(cam.f + X[..., None] * cam.r + Y[..., None] * cam.u); b = d @ cam.eye; h = 1 - (cam.eye @ cam.eye - b * b); mu = np.sqrt(np.maximum(h, 0)); return smoothstep(0, .26, mu)[..., None]


def funnels(tilt=.35, azimuth=0., rin=5., n=900, m=70, seed=0, warp=.08, rate=1.):
    """Accretion streams of a young star: gas leaves the disc's inner edge, follows a tilted dipole and falls on two arcs near the poles. Density
    rises inward as the stream narrows (r**-2.5). Channels: hydrogen glow. Also returns the landing places."""
    g = np.random.default_rng([90, seed]); up = np.arange(n) % 2 * 2 - 1; ax = np.array([np.sin(tilt) * np.cos(azimuth), np.sin(tilt) * np.sin(azimuth), np.cos(tilt)]); e = unit(np.cross([0, 1., 0], ax)); f = np.cross(ax, e); K = 60; own = g.integers(0, K, n) * 2 + (up > 0); cl = g.normal(0, .62, 2 * K); ph = cl[own] + g.normal(0, .05, n) + np.where(up > 0, np.pi, 0.); rmax = rin * (1 + .10 * g.normal(size=2 * K)[own] + .03 * g.normal(size=n))
    base = np.arcsin(np.sqrt(1 / rmax)); lam = np.linspace(0, 1, m)[None]; end = np.pi / 2 - .10; th = base[:, None] + (end - base[:, None]) * lam**.8; r = rmax[:, None] * np.sin(th)**2; wob = warp * wave(g, 2 * K, m, 4)[own] * lam; az = ph[:, None] + wob + .25 * lam**2                     # the disc end trails
    z = up[:, None] * np.cos(th); P = r[..., None] * (np.sin(th)[..., None] * (np.cos(az)[..., None] * e + np.sin(az)[..., None] * f) + z[..., None] * ax); w = .0055 * r**1.0; em = rate * np.exp(g.normal(0, .8, 2 * K))[own][:, None] * np.exp(g.normal(0, .5, n))[:, None] * r**-3.4 * np.exp(.45 * wave(g, 2 * K, m, 9)[own]) * smoothstep(1.0, .86, lam); v = np.concatenate([P, w[..., None], em[..., None]], -1); return v, P[:, 0], np.exp(g.normal(0, .3, n))
