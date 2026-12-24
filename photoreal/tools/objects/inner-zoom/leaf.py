"""The leaf ladder: a living leaf against the light, its skin, a pair of guard cells, one of their chloroplasts, the stacked membranes, one chlorophyll, its magnesium.
Every stage is looked at round the same point; lengths in um from there. leaf.py <out> [w h]"""
import math, os, sys
import numpy as np
import dense, label, matter
from scope import *
from quartz import ink, warm, scale01, trace, probe_atoms
SEED = 21
def plane(field, W, H): return np.meshgrid((np.arange(W) + .5 - W / 2) * field / W, (H / 2 - np.arange(H) - .5) * field / W)
def bend(Y): return 2600 * np.sin(Y / 38000 + .4)
def veins(x, y, px):
    """Share of vein, 0..1, by order: midrib, side veins, net, fine net. Each order's width follows what it must feed."""
    X, Y = x + 23000., y + 6000.; X = X + bend(Y) - bend(6000.); wx, wy = X + 900 * fbm(X / 9000, Y / 9000, 31, 3), Y + 900 * fbm(X / 9000, Y / 9000, 41, 3); out = np.zeros_like(x)
    def lay(d, w): return soft(w * 1.25 + px * .6, w * .55 - px * .2, d) * np.minimum(1, w / (px * .7))
    mid = np.abs(X); out = np.maximum(out, lay(mid, 520 - .004 * np.abs(Y).mean()))
    sp = 9500.; wy = wy + 2600 * fbm(X * 0 + np.sign(X) * 3, Y / 21000, 33, 2) + 900 * fbm(X / 13000, Y / 13000, 35, 3); s = (wy - .62 * np.abs(X) - 5e-6 * X * X * np.sign(1)) / sp + .5 * (X > 0) * .8; k = np.floor(s); d = np.abs(s - k - .5) * sp * .82; out = np.maximum(out, lay(d, 210 * (1 - .55 * np.clip(np.abs(X).mean() / 42000, 0, 1))))
    for size, w, sd in ((2100., 70., 51), (640., 26., 61)):
        d1, d2, I, J, vx, vy = cells(wx / size, wy / size + .3 * wx / size, sd); gap = (d2 - d1) * size * .5; out = np.maximum(out, lay(gap, w * (.55 + .9 * vhash(I // 2, J // 2, sd + 5))) * (.8 if w > 50 else .6)) if w > 50 else np.maximum(out, np.maximum(lay(gap, w), lay(np.where(vx * np.cos(6.28 * vhash(I, J, 67)) + vy * np.sin(6.28 * vhash(I, J, 67)) > -.05, np.abs(vy * np.cos(6.28 * vhash(I, J, 67)) - vx * np.sin(6.28 * vhash(I, J, 67)) + .05 * np.sin(vx * 9)) * size, 1e6), w * .55) * (vhash(I, J, 69) < .7)) * .6)      # the finest end blind among the cells
    return out
def outline(x, y):
    """Under 0 on the leaf: an egg with small teeth."""
    X, Y = x + 23000., y + 6000.; t = np.clip((Y + 62000) / 124000, 0, 1); w = 40000 * (np.sin(math.pi * t ** .8) ** .8) + 1; u = Y / 3300 + .25 * lattice_noise(Y / 5000, X * 0, 17); u = u - np.floor(u); saw = .5 + .5 * np.sin(2 * math.pi * u + .75 * np.sin(2 * math.pi * u)); return np.abs(X + bend(Y) - bend(6000.)) - w - 800 * saw * (w > 4000) - 700 * fbm(Y / 9000, X * 0 + np.sign(X), 19, 3)
def tissue(x, y, px, holes=True):
    """Pigment and scatter of the green layer by place: cells with their chloroplasts once a pixel can tell them."""
    m = 1 + .10 * fbm(x / 1500, y / 1500, 71, 4, px / 1500) + .16 * fbm(x / 130, y / 130, 73, 4, px / 130)
    if px < 12: d1, d2, I, J, *_ = cells(x / 38., y / 38., 81); e = (d2 - d1) * 38 / 2; vis = np.clip((12 - px) / 8, 0, 1); m = m * (1 - vis * (.75 * soft(5, 0, e) + .35 * (vhash(I, J, 82) - .5)))
    return m
def against_light(field, W, H):
    x, y = plane(field, W, H); px = field / W; v = veins(x, y, px); g = tissue(x, y, px); sun = np.exp(-((x / field - .12) ** 2 + (y / field - .16) ** 2) * 2.6)
    sick = soft(.35, .9, fbm(x / 14000, y / 14000, 91, 4)); od = (GREEN * np.array([1.12, 2.3, 1.2]))[None, None] * (3.4 * g * (1 - .66 * v))[..., None] * (1 - .16 * sick[..., None]) + np.array([.10, .20, .6]) * (.5 + .5 * v)[..., None]; T = np.exp(-od * np.array([1.5, 1.5, 1.35]))
    relief = -(np.gradient(blur(v, max(1., 60 / px)), axis=1) * .8 + np.gradient(blur(v, max(1., 60 / px)), axis=0) * -.6) * 1.0; sky = np.array([.05, .07, .09]) * (1 + 3.5 * np.clip(relief, -.25, 1))[..., None]; lit = (.13 + 1.75 * sun ** 1.6)[..., None] * np.array([1.10, 1., .80]); hole = np.zeros((H, W))
    for i in range(26):
        bx, by, R = (u01(SEED, 40, i, 1) - .5) * 100000, (u01(SEED, 40, i, 2) - .5) * 100000, 300 + 1500 * u01(SEED, 40, i, 3) ** 3; q = np.hypot(x - bx, y - by) / R + .3 * fbm((x - bx) / R, (y - by) / R, 600 + i, 3); hole = np.maximum(hole, soft(1.5, .8, q))
    T = T * (1 - .75 * hole[..., None] * np.array([.35, .75, .9])); a = T * lit * 3.0 + sky * .5
    if field > 3e4:
        o = sum(outline(x + dx * px, y + dy * px) for dx in (-.33, 0, .33) for dy in (-.33, 0, .33)) / 9; a = np.where((o < 0)[..., None], a, 0); bg = (np.array([.035, .05, .03]) + np.array([.55, .5, .3]) * (sun ** 5)[..., None] * .35 + .10 * np.array([.5, .7, .3]) * np.maximum(0, blur(fbm(x / 16000, y / 16000, 95, 2), W / 40))[..., None]); gy, gx = np.gradient(blur(o, .8), px); o = o / np.maximum(np.hypot(gx, gy), 1); k = soft(px * 1.1, -px * 1.1, o)[..., None]; a = a * k + bg * (1 - k)
    l = a.mean(-1, keepdims=True); a = a + .06 * l; return np.clip(1 - np.exp(-a * 1.05), 0, 1) ** (1 / 2.05)
# ---- the skin of the under side
STO = 105.
def jigsaw(x, y):
    """Address of the cell, distance to its wall (um), pattern of the pores. Walls wave because lobes of one cell grow into the next. The pair at the origin is the one we go to."""
    wx = x + 7.5 * np.sin(y / 4.6 + 2.6 * lattice_noise(x / 30, y / 30, 5)) + 3 * lattice_noise(x / 13, y / 13, 7); wy = y + 7.5 * np.sin(x / 4.9 + 2.6 * lattice_noise(x / 33, y / 33, 6)) + 3 * lattice_noise(x / 13, y / 13, 8); d1, d2, I, J, *_ = cells(wx / 58., wy / 58., 101); q = (d2 - d1) * 29.; gy, gx = np.gradient(q, abs(y[0, 0] - y[1, 0])); g = np.clip(np.hypot(gx, gy), .35, 3); return I, J, q / g
def pores(field):
    r = int(field / STO / 1.6) + 2; out = [(0., 0., .5)]
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            x, y = (i + .5 + .75 * (u01(SEED, i, j, 1) - .5)) * STO, (j + .5 + .75 * (u01(SEED, i, j, 2) - .5)) * STO
            if math.hypot(x, y) > 62: out.append((x, y, u01(SEED, i, j, 3) * 3.1416))
    return out
def grains(k, n=11):
    """Chloroplasts of guard cell pair k: along the bent cell, side, size, depth."""
    return [(side, -1.15 + 2.3 * (i + .5 + .7 * (u01(SEED, k, side, i, 5) - .5)) / n, u01(SEED, k, side, i, 6), 2.0 + 1.0 * u01(SEED, k, side, i, 7), (u01(SEED, k, side, i, 8) - .5) * 6) for side in (-1, 1) for i in range(n)]
def skin(field, W, H, mode):
    v = View(field, W, H, na=1.2 if field < 90 else .75, planes=5, deep=8); x, y = plane(field, W, H); I, J, e = jigsaw(x, y); P = pores(field); near = np.full(x.shape, 1e9)
    for (a, b, t) in P: near = np.minimum(near, np.hypot((x - a) * math.cos(t) + (y - b) * math.sin(t), 1.62 * ((y - b) * math.cos(t) - (x - a) * math.sin(t))) - 16.)
    e = np.minimum(e, np.maximum(near, 0)); body = near > 0; dome = np.where(body, 9 * np.sqrt(np.clip(e / 9, 0, 1)), 0); v.phase[2] += .028 * dome; wall = soft(max(1.4, 1.3 * v.px), .4, e) * body; v.phase[2] += .10 * wall * 1.3; v.take[2] += (wall * .22)[..., None] * np.array([.55, .6, .95]) * (mode != 'glow'); v.phase[3] += .012 * 6 * fbm(x / 7, y / 7, 111, 4, v.px / 7)
    if mode != 'glow': under = np.exp(-(tissue(x, y, v.px) * .62 * (1 - .8 * blur(veins(x, y, v.px), 9 / v.px)))[..., None] * GREEN * 1.1); v.take[0] += -np.log(under) * (.55 + .45 * blur(np.maximum(0, fbm(x / 34, y / 34, 113, 2)), 12 / v.px))[..., None]
    if mode == 'glow': v.glow[2] += (wall * .9)[..., None] * np.array([.05, .55, .75]) * .55
    for k, (a, b, t) in enumerate(P):
        w = v.at(a, b, t, 20)
        if w is None: continue
        _, X, Y, _ = w; sc = 1. if k == 0 else .78 + .42 * u01(SEED, k, 61); X, Y = X / sc, Y / sc; gape = 1. if k == 0 else .15 + 1.1 * u01(SEED, k, 62)
        for s in (-1, 1):
            bend = s * 5.3 * np.sqrt(np.clip(1 - (X / 16.) ** 2, 0, 1)); d = np.abs(Y - bend); r = np.minimum(4.0 * np.clip(1 - (X / 16.) ** 4, 0, 1) ** .4, np.abs(bend) + .25); th = 2 * np.sqrt(np.maximum(r * r - d * d, 0)); v.add(w, .040, th); lip = np.exp(-((Y - s * (.4 + 1.2 * gape) * np.sqrt(np.clip(1 - (X / 7.5) ** 2, 0, 1))) / .5) ** 2) * (np.abs(X) < 7.7); v.add(w, .10, lip * 1.4)
            if mode == 'glow': v.glow[2][w[0]] += (np.exp(-((d - r) / .45) ** 2) * (np.abs(X) < 15.8))[..., None] * np.array([.05, .55, .75]) * .55
        slit = soft(.3, -.3, np.abs(Y) - 1.25 * gape * np.sqrt(np.clip(1 - (X / 7.2) ** 2, 0, 1))) * (np.abs(X) < 7.2); v.take[2][w[0]] += (slit * (.0 if mode == 'glow' else 1.0))[..., None]
        for (s, u, q, R, z) in grains(k):
            gx = u * 11.; gy = s * (5.3 * math.sqrt(1 - (gx / 16.) ** 2) + (q - .5) * 2.4)
            if k == 0 and s == 1 and abs(u) < .13: gx, gy, R, z = 0., 5.3, 2.7, 0.
            c, sn = math.cos(t), math.sin(t); g = v.at(a + gx * c - gy * sn, b + gx * sn + gy * c, t + (q - .5) * 1.2, R * 1.3, z)
            if g is None: continue
            tt = ball(g[1], g[2], R * 1.1, R * .8) * .62; spots = 1 + .35 * lattice_noise(g[1] / .55, g[2] / .55, 120 + int(q * 99))
            if mode == 'glow': d9, *_ = cells(g[1] / .62, g[2] / .62, 700 + int(q * 99)); v.glow[g[3]][g[0]] += (tt * (.42 + 1.25 * soft(.5, .12, d9)))[..., None] * np.array([.95, .035, .02]) * .30
            else: v.add(g, .05, tt, GREEN, .34)
    return v.picture(mode, per=260 if mode == 'glow' else 900, gain=1.05 if mode == 'glow' else .9)
# ---- one chloroplast in thin section: 70 nm of stained resin under electrons
def stacks():
    """Piles of thylakoids: middle, width, number of sheets, tilt (um). The one at the origin is where we go on."""
    out = [(0., 0., .43, 15, .12)]
    for i in range(400):
        x, y = (u01(SEED, 7, i, 1) - .5) * 5.0, (u01(SEED, 7, i, 2) - .5) * 2.0; w = .28 + .28 * u01(SEED, 7, i, 3); n = 5 + int(14 * u01(SEED, 7, i, 4) ** 1.6)
        if (x / 2.35) ** 2 + (y / .92) ** 2 > .86 or math.hypot((x + .95) / .72, (y - .28) / .34) < 1: continue
        if all(abs(x - a) > (w + c) * .5 + .05 or abs(y - b) > (n + m) * .00785 + .05 for a, b, c, m, _ in out): out.append((x, y, w, n, .12 + .22 * (u01(SEED, 7, i, 5) - .5)))
    return out
REP, MEM, LUM = 15.7, 4.0, 4.5   # nm (SEARCH: 15.7 repeat, 4.5 lumen, 3.2 gap)
def sheets(z, px):
    """Stain across a pile by height z in nm: two membranes to each sack, with lumen between; blurred to the pixel."""
    s = max(px * .5, .8); f = 0.
    u = z / REP; u = (u - np.floor(u)) * REP
    for c in (REP / 2 - LUM / 2 - MEM / 2, REP / 2 + LUM / 2 + MEM / 2):
        for k in (-1, 0, 1): f = f + np.exp(-((u - c + k * REP) ** 2) / (2 * (s * s + (MEM * .36) ** 2))) * MEM * .36 / math.sqrt(s * s + (MEM * .36) ** 2)
    return f
def plastid(field, W, H, seed=3):
    x, y = plane(field, W, H); px = field / W; bx = x + .0; by = y - .10 * (x / 2.6) ** 2; q = np.sqrt((bx / 2.75) ** 2 + (by / 1.16) ** 2) + .018 * fbm(x / .6, y / .6, 131, 3); inside = q < 1; edge = (q - 1) * 1.16
    cyt = .27 + .10 * fbm(x / .25, y / .25, 181, 3); wl = y - 1.62 - .12 * np.sin(x * .9) - .05 * fbm(x / .5, y / .5, 183, 3); vac = y + 1.42 + .10 * np.sin(x * 1.3 + 1) + .05 * fbm(x / .6, y / .6, 185, 3); cyt = np.where(wl > 0, .34 + .05 * np.sin(wl * 60 + 2 * fbm(x / .4, y / .4, 187, 2)), cyt); cyt = np.where(vac < 0, .055, cyt)
    for c, wd in ((wl + .035, .0045), (vac - .0, .0045)): cyt = cyt + .45 * np.exp(-(c / max(wd, px * .6)) ** 2) * min(1, .0075 / px)
    mx, my = x - 2.62, y + .93; mq = np.sqrt((mx / .52) ** 2 + (my / .30) ** 2) + .05 * fbm(x / .3, y / .3, 189, 2); mito = mq < 1; cyt = np.where(mito, .46 + .22 * soft(.35, .75, np.sin(mx * 48 + 7 * fbm(x / .22, y / .22, 191, 2))) * (np.abs(my + .05 * np.sin(mx * 20)) < .30 * (.35 + .65 * lattice_noise(mx * 8, my * 0, 192) ** 2)), cyt); cyt = cyt + .40 * np.exp(-((mq - 1) * .3 / max(.006, px * .7)) ** 2) * min(1, .012 / px); rb2 = cells(x / .045, y / .045, 193); free = (wl < -.05) & (vac > .03) & ~mito & ~inside; cyt = cyt + np.where(free & (vhash(rb2[2], rb2[3], 195) < .33), .33 * soft(.40, .2, rb2[0]), 0); a = np.where(inside, .30, cyt) + .05 * fbm(x / .06, y / .06, 133, 5, px / .06) * np.where(inside, 1, .8) * (vac > 0); rib = cells(x / .034, y / .034, 137); a += np.where(inside & (vhash(rib[2], rib[3], 139) < .24), .30 * soft(.42, .25, rib[0]), 0)
    for off in (0., .021): a += .42 * np.exp(-((edge - .012 + off) / max(.0045, px * .6)) ** 2) * min(1., .0075 / px)
    st = np.hypot((x + .95) / .52, (y - .28) / .22) + .05 * fbm(x / .4, y / .4, 141, 2); star = soft(1.03, .97, st); a = a * (1 - star) + (.15 + .03 * fbm(x / .3, y / .3, 197, 3) + .10 * np.exp(-((st - 1) / .03) ** 2)) * star
    # single membranes that join the piles
    wav = by + .05 * fbm(x / .9, y / .9, 143, 3) - .12 * x * 0; lam = np.zeros_like(a)
    for k in range(9): yy = -.8 + 1.6 * (k + .5 * u01(SEED, 8, k)) / 8; d = wav - yy - .06 * np.sin(x * 2.2 + 6 * u01(SEED, 9, k)); s = max(.004, px * .55); lam = np.maximum(lam, (np.exp(-((d - .005) / s) ** 2) + np.exp(-((d + .005) / s) ** 2)) * min(1, .0065 / px) * (lattice_noise(x / .45, y / .3 + k * 3, 147) > -.45))
    a = a + .52 * lam * (q < .93) * (1 - star)
    for i in range(16):
        c = (u01(SEED, 10, i, 1) - .5) * 4.2, (u01(SEED, 10, i, 2) - .5) * 1.4; r = .022 + .035 * u01(SEED, 10, i, 3) ** 2; d = np.hypot(x - c[0], (y - c[1]) * (1 + .3 * u01(SEED, 10, i, 4))) + .1 * r * fbm((x - c[0]) / r, (y - c[1]) / r, 640 + i, 2); a = np.maximum(a, (.72 + .15 * u01(SEED, 10, i, 5)) * soft(r * 1.15 + px, r * .8 - px, d))
    for (cx, cy, w, n, t) in stacks():
        X, Y = (x - cx) * math.cos(t) + (y - cy) * math.sin(t), (y - cy) * math.cos(t) - (x - cx) * math.sin(t); Y = Y - .025 * np.sin(X * 6 + cx * 9) - .010 * fbm(X / .12, Y / .3 + cx, 199, 2); h = n * REP * 1e-3 / 2; idx = np.floor(Y / (REP * 1e-3) + n / 2); key = int((cx + 9) * 1e3); half = w / 2 * (1 + .30 * (vhash(idx, np.full(idx.shape, key), 151) - .5) - .34 * np.clip(np.abs(idx - n / 2 + .5) / (n / 2), 0, 1) ** 4 + .05 * lattice_noise(Y / .03, np.full(Y.shape, key * .37), 152)); X = X + .04 * (vhash(np.floor(idx / 4), np.full(idx.shape, key), 154) - .5); k = (np.abs(Y) < h) * soft(half + px, half - px, np.abs(X)); z = Y * 1e3 + (n / 2) * REP; loop = px < .0045; swell = 1 + .10 * lattice_noise(X / .09, idx * 1.7, 201); pat = .30 + .58 * sheets(z, px * 1e3) * (.75 + .25 * lattice_noise(X / .05, idx * 2.3, 203)) * swell; rim = np.exp(-((np.abs(X) - half) / max(.004, px * .7)) ** 2) * .22; 
        if loop:                                                                                                 # each sack closes round its own end
            q = np.hypot(np.maximum(np.abs(X) - half, 0) * 1e3, z - (idx + .5) * REP); wd = math.hypot(MEM * .36, px * 500); st_ = np.exp(-((q - LUM / 2 - MEM / 2) / (1.41 * wd)) ** 2) * MEM * .36 / wd * (.75 + .25 * lattice_noise(X / .05, idx * 2.3, 203)); cover = soft(8.6, 6.8, q) * (np.abs(Y) < h); a = a * (1 - cover) + cover * np.clip(.24 + .74 * st_ + .10 * (q > LUM / 2 + MEM), 0, 1)
        else: a = a * (1 - k) + k * np.clip(pat + rim, 0, 1)
    a = blur(a, 1.4e-3 / px); g = np.random.Generator(np.random.PCG64(seed)); t = np.exp(-1.25 * a); t = counts(t, 420, seed) * (1 + .05 * fbm(x / field * 3, y / field * 3, 153, 2)); t = (t - .26) / (.92 - .26); return np.clip(t, 0, 1)[..., None] * np.array([1., 1., .985])
def frozen(field_nm, W, H, seed=5):
    """The same pile, unstained, frozen in ice: a few electrons a square angstrom, seen a little out of focus. Knobs in the lumen are photosystem II."""
    x, y = plane(field_nm, W, H); px = field_nm / W; Y = y - 7 * np.sin(x / 46. + .6) - 2.2 * fbm(x / 30, y / 60, 211, 2) - .10 * x; z = Y + 7.5 * REP; f = np.zeros_like(x); u = z / REP; n = np.floor(u); u = (u - n) * REP; c1 = REP / 2 - LUM / 2 - MEM / 2; c2 = REP / 2 + LUM / 2 + MEM / 2
    for c in (c1, c2):
        for lf in (-1.35, 1.35): f += np.exp(-((u - c - lf) / .85) ** 2) * .9
        f += .35 * np.exp(-((u - c) / 2.2) ** 2)
    for side, c in ((0, c1 + 3.7), (1, c2 - 3.7)):
        k = np.floor(x / 13. + .37 * n + side * .5); jx = (k + .5 + .7 * (vhash(k, n, 161 + side) - .5) - .37 * n - side * .5) * 13.; on = vhash(k, n, 163 + side) < .62; f += on * 1.25 * np.exp(-(((x - jx) / 3.6) ** 4 + ((u - c) / 2.0) ** 2)) + on * .5 * np.exp(-(((x - jx) / 5.2) ** 4 + ((u - (c1 if side == 0 else c2)) / 2.6) ** 2))
    n0 = np.floor(z / REP); endx = 46 + 16 * (vhash(n0, n0 * 0, 213) - .5) - .9 * np.abs(n0 - 7); inn = soft(1.2, -1.2, x - endx); u0 = z / REP - n0 - .5; cap = np.exp(-((np.hypot(np.maximum(x - endx, 0), u0 * REP) - (LUM / 2 + MEM / 2)) / 1.9) ** 2) * (x >= endx); top = (n0 >= 1) & (n0 <= 13); f = (f * inn + 1.1 * cap) * top; rb = cells(x / 13, y / 13, 215); f += ((x > endx + 7) | ~top) * (vhash(rb[2], rb[3], 217) < .5) * .9 * np.exp(-(rb[0] * 13 / 4.6) ** 4); f += .22 * fbm(x / 6, y / 6, 167, 3, px / 6); F = np.fft.rfft2(f - f.mean()); ky, kx = np.fft.fftfreq(H, px)[:, None], np.fft.rfftfreq(W, px)[None]; k2 = kx * kx + ky * ky; lam = .00197; df = 1800.; ctf = np.sin(math.pi * lam * df * k2 + .07) * np.exp(-k2 * 1.6); img = np.fft.irfft2(F * ctf, f.shape); img = 1 - .30 * img / img.std() * .5; img = counts(img, 60 * px * px * 9, seed); img = blur(img, .32 / px); m, s = img.mean(), img.std(); return np.clip(.5 + (img - m) / s * .17, 0, 1)[..., None] * np.ones(3)
def membrane(field_nm, W, H):
    """The face of one sack, felt by a probe in water: photosystem II, in pairs, stands 4 nm proud among the smaller antennas."""
    x, y = plane(field_nm, W, H); z = .25 * fbm(x / 3, y / 3, 171, 3); d1, d2, I, J, vx, vy = cells(x / 19 + .3 * fbm(x / 60, y / 60, 221, 2), y / 19, 173, .95); a = 3.14159 * vhash(I, J, 175); full = .55 + .5 * vhash(I, J, 223); X, Y = (vx * np.cos(a) + vy * np.sin(a)) * 21, (vy * np.cos(a) - vx * np.sin(a)) * 21; hill = lambda x0, y0, r, h: h * np.exp(-(((X - x0) ** 2 + (Y - y0) ** 2) / r ** 2) ** 1.3); q = np.maximum(hill(4.1, 1.2, 3.1, 3.9), hill(-4.1, -1.2, 3.1, 3.9)); q = np.maximum(q, np.maximum(hill(2.2, -2.6, 2.4, 2.9), hill(-2.2, 2.6, 2.4, 2.9))); z = np.maximum(z, q * full + .5 * fbm(x / 2.2, y / 2.2, 225, 2) * (q > 1))
    e1, e2, K, L, wx, wy = cells(x / 8.2, y / 8.2, 177, .6); b = 2.0944 * vhash(K, L, 179); R = np.hypot(wx, wy) * 8.2; th = np.arctan2(wy, wx) - b; z = np.maximum(z, (.35 + .5 * vhash(K, L, 227)) * np.exp(-((R - 1.7) / 1.7) ** 2) * (.75 + .25 * np.cos(3 * th))); z = blur(z, .55 / (field_nm / W)); return warm(scale01(trace(z, .05, 9, .4)))
def stages(w, h, q=1., tmp=None):
    yield .115, 'light, camera', 'a leaf against a low sun', against_light(115000., w, h)
    yield .0115, 'light, macro lens', 'the net of veins: no green cell far from water', against_light(11500., w, h)
    yield 900e-6, 'light microscope', 'the under side: skin cells like a jigsaw, breathing pores', skin(900., w, h, 'dic')
    yield 150e-6, 'light microscope', 'pores, each held by two green guard cells', skin(150., w, h, 'dic')
    yield 34e-6, 'light, fluorescence', "chlorophyll's own deep red; walls dyed blue", skin(34., w, h, 'glow')
    yield 6.4e-6, 'electrons, through a thin slice (TEM)', 'one chloroplast: piles of membrane, starch (pale)', plastid(6.4, w, h)
    yield 1.0e-6, 'electrons, through a thin slice (TEM)', 'one pile: flat sacks, 15.7 nm apart', plastid(1.0, w, h)
    yield 150e-9, 'electrons, through ice (cryo-EM)', 'each sack: two skins and the gap between', frozen(150., w, h)
    yield 85e-9, 'probe in water (AFM)', 'the face of a sack: photosystem II in pairs', membrane(85., w, h)
    E, P, _ = matter.chlorophyll(); mid = (P.max(0) + P.min(0)) / 2; f = 1.42 * max(np.ptp(P[:, 0]), np.ptp(P[:, 1]) * 1.25); a = np.log1p(dense.project(E, P - np.array([mid[0], mid[1] - .03 * f, 0]), f, w, h, eye=60) / .35); yield f * 1e-10, 'drawn: density of electrons, computed', 'one chlorophyll a: a flat ring round magnesium, and its oily tail', ink(a, np.percentile(a, 99.8))
    f = 6.6; a = np.log1p(dense.project(E, P, f, w, h) / .8); yield f * 1e-10, 'drawn: density of electrons, computed', 'magnesium held by four nitrogens', ink(a, np.percentile(a, 99.9))
    f = 17.; a = dense.nucleus('Mg', f, w, h); yield f * 1e-15, 'drawn: charge, as measured by scattered electrons', 'the nucleus of magnesium-24, 40 000 times smaller', ink(a)
if __name__ == '__main__':
    out = sys.argv[1]; w, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (400, 300); os.makedirs(out, exist_ok=True); E, P, _ = matter.chlorophyll(); L = [label.label(a, f, t, s) for f, t, s, a in stages(w, h)]; n = [(P[i, 0], P[i, 1], 'N') for i in range(len(P)) if matter.EL[E[i]] == 'N'] ; label.names(L[10], [(0, 0, 'Mg')] + n, 6.6); label.grid(L, 4).save(out + '/ladder-leaf.png')
