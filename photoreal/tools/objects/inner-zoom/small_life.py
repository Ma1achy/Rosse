"""Small living things as records: a kind names a maker and its ranges; the seed fills them in; the place decides which kinds and how many. Makers add thickness and pigment to a View (scope.py).
Sizes in um. Motion: pose(kind, t) in closed form, no coasting: speed ends within a microsecond of the push (see motion.py)."""
import math
import numpy as np
from scope import *
KINDS = {
    # name: maker, length range, how many in a ul by place, pigment
    'centric': dict(make='centric', size=(40, 110), sea=.010, pond=.004, pig=GOLD), 'pennate': dict(make='pennate', size=(35, 120), sea=.02, pond=.05, pig=GOLD), 'chain': dict(make='chain', size=(12, 22), sea=.02, pond=.0, pig=GOLD),
    'horned': dict(make='horned', size=(90, 160), sea=.008, pond=.001, pig=GOLD), 'armoured': dict(make='armoured', size=(25, 45), sea=.03, pond=.006, pig=GOLD), 'ciliate': dict(make='ciliate', size=(45, 170), sea=.006, pond=.02, pig=None),
    'whip': dict(make='whip', size=(5, 14), sea=.6, pond=1., pig=GREEN), 'desmid': dict(make='desmid', size=(70, 260), sea=0, pond=.012, pig=GREEN), 'thread': dict(make='thread', size=(24, 34), sea=0, pond=.006, pig=GREEN),
    'colony': dict(make='colony', size=(120, 260), sea=0, pond=.004, pig=GREEN), 'plate': dict(make='plate', size=(40, 90), sea=0, pond=.012, pig=GREEN), 'beads': dict(make='beads', size=(4, 6), sea=.004, pond=.015, pig=CYAN), 'rod': dict(make='rod_', size=(1.2, 3.2), sea=800, pond=2500, pig=None), 'copepod': dict(make='copepod', size=(900, 1500), sea=.0004, pond=.0003, pig=RED)}
class Things:
    def __init__(s, v, seed=1): s.v, s.seed = v, seed
    def r(s, *w): return u01(s.seed, *w)
    def put(s, kind, x, y, a, size=None, z=0., k=0):
        K = KINDS[kind]; lo, hi = K['size']; size = size or lo + (hi - lo) * s.r(k, 90); getattr(s, K['make'])(x, y, a, size, z, k, K['pig'])
    def dots(s, w, X, Y, inside, n, reach, R, pig, k, amount=.33, glow=None):
        """Chloroplasts or grains: n eggs of radius about R at seeded places for which inside(x, y) holds."""
        got = 0; i = 0
        while got < n and i < n * 6:
            i += 1; px, py = (s.r(k, i, 1) * 2 - 1) * reach[0], (s.r(k, i, 2) * 2 - 1) * reach[1]
            if not inside(px, py): continue
            got += 1; q = R * (.7 + .6 * s.r(k, i, 3)); a = 3.14 * s.r(k, i, 4); dx, dy = X - px, Y - py; m = dx * dx + dy * dy < q * q * 1.7
            if m.any(): t = np.where(m, ball(dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a), q * 1.2, q * .8), 0); s.v.add(w, .045, t, pig, amount, haze=.03 if pig is None else 0)
    def centric(s, x, y, a, d, z, k, pig):
        w = s.v.at(x, y, a, d * .55, z); R = d / 2
        if not w: return
        X, Y = w[1:3]; r = np.hypot(X, Y); th = np.arctan2(Y, X); px = s.v.px; s.v.add(w, .012, 9 * np.sqrt(np.clip(1 - (r / R) ** 8, 0, 1)) * (r < R)); rim = np.exp(-((r - R * .965) / (R * .02 + px * .5)) ** 2); s.v.add(w, .10, rim * 1.8)
        p = (1.5 + 1.6 * s.r(k, 1)) * (1 + R * .008)                                                                                 # pores in rows out from the middle, new rows let in where there is room
        if px < p * .55: g1, g2, *_ = cells(X / p, Y / p, 300 + k, .16, True); s.v.add(w, .10, .8 * soft(.40, .22, g1) * (r < R * .94) + .4 * np.cos(th * round(2 * math.pi * R / p / 6)) * 0)
        s.v.add(w, .06, .5 * (.5 + .5 * np.cos(th * 40)) * soft(R * .8, R * .95, r) * (r < R)); s.dots(w, X, Y, lambda u, v: u * u + v * v < (R * .84) ** 2, int(R * (.6 + 1.1 * s.r(k, 6))), (R, R), 2.2 + 1.6 * s.r(k, 7), pig, k); s.v.add(w, .03, ball(X - R * .4 * s.r(k, 2), Y - R * .3 * (s.r(k, 3) - .5), R * (.14 + .12 * s.r(k, 4)))); s.v.add(w, .07, 1.2 * soft(R * .16, R * .10, r) * (s.r(k, 5) > .5))
    def pennate(s, x, y, a, L, z, k, pig):
        w = s.v.at(x, y, a, L * .55, z)
        if not w: return
        X, Y = w[1:3]; q = X / (L / 2); wd = L * (.07 + .08 * s.r(k, 1)); h = wd * np.clip(1 - np.abs(q) ** (2.2 + 1.6 * s.r(k, 2)), 0, 1) ** .7; sig = .10 * wd * np.sin(q * 3.14) * (s.r(k, 3) > .4) * 3; Y2 = Y - sig; m = np.abs(Y2) < h; t = np.sqrt(np.clip(1 - (Y2 / np.maximum(h, 1e-6)) ** 6, 0, 1)) * m * wd * .9; s.v.add(w, .03, t); s.v.add(w, .10, 1.1 * np.exp(-((np.abs(Y2) - h * .95) / max(.5, s.v.px)) ** 2) * (np.abs(q) < 1))
        if s.v.px < .7: s.v.add(w, .07, .35 * (np.cos(X * 2 * math.pi / 1.7) > .1) * m * (np.abs(Y2) > h * .16)); s.v.add(w, .12, .8 * np.exp(-(Y2 / .35) ** 2) * (np.abs(q) < .93) * (np.abs(q) > .04))
        for e in (-1, 1): s.v.add(w, .045, np.clip(ball(X * .6 , Y2 - e * wd * .48, L * .24, wd * .34), 0, 4), pig, .30)
        s.v.add(w, .03, ball(X, Y2, wd * .5)); [s.v.add(w, .12, ball(X - e * L * .19, Y2, wd * .16)) for e in (-1, 1)]
    def chain(s, x, y, a, D, z, k, pig):
        n = 5 + int(6 * s.r(k, 1)); Ln = D * (.45 + .75 * s.r(k, 3)); spread = .25 + 1.6 * s.r(k, 4); w = s.v.at(x, y, a, n * Ln * .5 + D * 5, z)
        if not w: return
        X, Y = w[1:3]; Y = Y - 2.2 * D * ((X / (n * Ln)) ** 2) * (s.r(k, 2) - .5) * 2
        for i in range(n):
            c = (i - n / 2 + .5) * Ln; dx = X - c; b = (np.abs(dx) < Ln * .43) & (np.abs(Y) < D * .5); t = np.sqrt(np.clip(1 - (Y / (D * .5)) ** 2, 0, 1)) * b * D * .8; s.v.add(w, .022, t); s.v.add(w, .10, .7 * np.exp(-((np.abs(dx) - Ln * .42) / .5) ** 2) * (np.abs(Y) < D * .5))
            for j in range(3): s.v.add(w, .045, ball(dx - (s.r(k, i, j, 4) - .5) * Ln * .6, Y - (s.r(k, i, j, 5) - .5) * D * .6, 3.0, 2.0), pig, .33)
            for e in (-1, 1):
                for f in (-1, 1):
                    u = e * Y - D * .42; ln = D * (3 + 2.2 * s.r(k, i, e, f)); path = c + f * Ln * .44 + f * .06 * np.maximum(u, 0) ** 1.35 * spread * (.35 + .8 * abs(i - n / 2) / n); s.v.add(w, .14, .9 * np.exp(-((X - path) / max(.45, s.v.px * .6)) ** 2) * (u > 0) * (u < ln) * min(1, .45 / (s.v.px * .6)))
    def armoured(s, x, y, a, D, z, k, pig):
        w = s.v.at(x, y, a, D * 1.6, z)
        if not w: return
        X, Y = w[1:3]; ax, by, bend, wag = D * (.44 + .18 * s.r(k, 1)), D * (.36 + .14 * s.r(k, 2)), 1.6 * (s.r(k, 3) - .5), 6.28 * s.r(k, 4); t = ball(X, Y * (1 + .25 * s.r(k, 5) * X / D), ax, by); s.v.add(w, .035, t); s.v.add(w, .09, 1.2 * np.exp(-((X + .06 * D * np.cos(Y / D * 5)) / (D * .035)) ** 2) * (t > 0)); d1, d2, *_ = cells(X / (D * .3), Y / (D * .3), 320 + k); s.v.add(w, .09, .7 * soft(.10, .02, d2 - d1) * (t > 0)); s.dots(w, X, Y, lambda u, v: (u / ax) ** 2 + (v / by) ** 2 < .62, 12 + int(16 * s.r(k, 6)), (D / 2, D / 2), D * (.05 + .03 * s.r(k, 7)), pig, k, .5); s.v.add(w, .06, ball(X - D * .16, Y, D * .15)); tail = X + D * .5; s.v.add(w, .12, .5 * np.exp(-((Y - bend * tail - D * .12 * np.sin(tail / D * 9 + wag)) / max(.35, s.v.px * .6)) ** 2) * (tail < 0) * (tail > -D * 1.0))
    def horned(s, x, y, a, L, z, k, pig):
        w = s.v.at(x, y, a, L * .8, z)
        if not w: return
        X, Y = w[1:3]; D = L * .26; A, B = D * (.45 + .3 * s.r(k, 1)), D * (.40 + .25 * s.r(k, 2)); h1, h2, h3, c0 = .45 + .30 * s.r(k, 3), .12 + .40 * s.r(k, 4), .10 + .40 * s.r(k, 5), .3 + 1.1 * s.r(k, 6); t = ball(X, Y, A, B); horn = lambda x0, y0, c, ln, r: rod_curve(X, Y, x0, y0, c, ln, r); t = np.maximum(t, horn(D * .4, 0, .08 * (s.r(k, 7) - .5), L * h1, D * .12)); t = np.maximum(t, horn(-D * .3, D * .3, c0, L * h2, D * .10)); t = np.maximum(t, horn(-D * .3, -D * .3, -c0 * .8, L * h3, D * .10)); s.v.add(w, .045, t); s.v.add(w, .09, np.exp(-(X / (D * .06)) ** 2) * (np.abs(Y) < D * .5) * 1.4); s.dots(w, X, Y, lambda u, v: (u / D) ** 2 + (v / D) ** 2 < .24, 20, (D * .5, D * .5), D * .07, pig, k, .5)
        if s.v.px < 1.2: d1, *_ = cells(X / 3.2, Y / 3.2, 330 + k); s.v.add(w, .06, .5 * soft(.35, .15, d1) * (t > .5))
    def ciliate(s, x, y, a, L, z, k, pig):
        w = s.v.at(x, y, a, L * .72, z)
        if not w: return
        X, Y = w[1:3]; q = X / (L / 2); wd = L * (.16 + .08 * s.r(k, 1)); h = wd * np.sqrt(np.clip(1 - q * q, 0, 1)) * (1 + .22 * q + .10 * np.sin(q * 4)); Y2 = Y - .1 * wd * np.sin(q * 2.5); t = 2 * np.sqrt(np.maximum(h * h - Y2 * Y2, 0)); s.v.add(w, .022, t, haze=.0012); s.v.add(w, .07, .9 * np.exp(-((np.abs(Y2) - h) / max(.6, s.v.px)) ** 2) * (np.abs(q) < 1))
        out = np.abs(Y2) - h; lean = X + 3.2 * np.sin(X * .16 + 5 * s.r(k, 2)); comb = .5 + .5 * np.cos((lean + out * .6) * 2 * math.pi / max(1.9, s.v.px * 2.6)); s.v.add(w, .16, 1.0 * comb ** 3 * (out > -1) * (out < min(9, L * .06) * (.7 + .3 * np.sin(X * .23))) * (np.abs(q) < 1.02)); s.v.add(w, .035, ball(X + L * .06, Y2 - wd * .1, L * .14, wd * .42), DUST, .012)
        gx, gy = X - L * .10, Y2 - wd * .62; s.v.add(w, -.020, ball(gx * .9 + gy * .5, gy, L * .17, wd * .30)); s.v.add(w, .10, 1.2 * np.exp(-((np.hypot(gx / (L * .17), gy / (wd * .34)) - 1) * wd * .3 / 1.2) ** 2) * (gy < 0))      # the groove to its mouth
        for e in (-1, 1):
            for j in range(7): an = j * .8976 + e; rr = np.hypot(X - e * L * .30, Y2); s.v.add(w, -.03, 3.2 * np.exp(-((((np.arctan2(Y2, X - e * L * .30) - an + math.pi) % (2 * math.pi)) - math.pi) * rr / 1.5) ** 2) * (rr > wd * .28) * (rr < wd * .62) * (np.abs(Y2) < h))
        for i in range(16): u, c = (s.r(k, i, 5) - .5) * L * .7, (s.r(k, i, 6) - .5) * wd * 1.0; R = wd * (.09 + .12 * s.r(k, i, 7)); s.v.add(w, .05, ball(X - u, Y2 - c, R), GREEN if s.r(k, i, 8) < .45 else GOLD, .22)
        for e in (-1, 1): s.v.add(w, -.022, ball(X - e * L * .30, Y2, wd * .26))
        s.v.add(w, .07, 1.0 * np.exp(-((Y2 - wd * .25 - X * .5) / 1.4) ** 2) * (X > -L * .02) * (X < L * .27))
    def whip(s, x, y, a, D, z, k, pig):
        w = s.v.at(x, y, a, D * 3.2, z)
        if not w: return
        X, Y = w[1:3]; s.v.add(w, .04, ball(X, Y, D * .55, D * .42), pig, .20); s.v.add(w, .05, ball(X + D * .1, Y, D * .3, D * .2), pig, .3)
        for e in (-1, 1): u = X - D * .5; s.v.add(w, .14, .35 * np.exp(-((Y - e * (D * .12 + .30 * u + .22 * D * np.sin(u / D * 4 + 6 * s.r(k, 3)))) / max(.25, s.v.px * .6)) ** 2) * (u > 0) * (u < D * 1.6) * min(1, .5 / s.v.px))
    def desmid(s, x, y, a, L, z, k, pig):
        w = s.v.at(x, y, a, L * .6, z)
        if not w: return
        X, Y = w[1:3]
        if s.r(k, 1) < .5:                                                                                     # a crescent
            bow = .15 + .75 * s.r(k, 5); fat = .055 + .06 * s.r(k, 6); Y2 = Y + bow * X * X / L; q = X / (L * .5); h = L * fat * np.clip(1 - np.abs(q) ** 2.6, 0, 1) ** .8; t = 2 * np.sqrt(np.maximum(h * h - Y2 * Y2, 0)); ridge = .72 + .28 * np.cos(Y2 / np.maximum(h, .1) * 7); s.v.add(w, .035, t, None); s.v.add(w, .02, t * ridge * (np.abs(X) > L * .018) * (np.abs(q) < .86), pig, .085); [s.v.add(w, .08, ball(X - c * L * .38, Y2, 2.6)) for c in (-.75, -.45, -.2, .2, .45, .75)]
        else:                                                                                                  # two halves, notched and lobed
            D = L * .38; th = np.arctan2(np.abs(Y), np.abs(X) - D * .08); r = np.hypot(np.abs(X) - D * .08, Y); nl = (4, 6, 9, 12)[int(4 * s.r(k, 7))]; dp = .05 + .09 * s.r(k, 8); lob = D * (.93 - dp + dp * np.cos(th * nl) + dp * .55 * np.cos(th * nl * 2)) * (1 - .22 * (s.r(k, 9) - .3) * np.cos(th) ** 2); gap = .022 * D * np.clip((np.abs(Y) - D * .15) / (D * .3), 0, 1.5); m = (r < lob) & (np.abs(X) > gap); deep = np.minimum(1, (np.abs(X) - gap) / (D * .05) + 1.0 * (np.abs(Y) < D * .15)); t = np.where(m, np.sqrt(np.clip(1 - (r / lob) ** 4, .0, 1)) * D * .22 * np.sqrt(np.clip(deep, 0, 1)), 0); s.v.add(w, .035, t); s.v.add(w, .02, t * (.75 + .25 * np.cos(th * nl)) * (r < lob * .92), pig, .12); s.v.add(w, .04, ball(X, Y, D * .13)); [s.v.add(w, .07, ball(np.abs(X) - D * (.2 + .5 * s.r(k, i, 3)), Y - D * (s.r(k, i, 4) - .5), 2.6)) for i in range(5)]
    def thread(s, x, y, a, D, z, k, pig):
        w = s.v.at(x, y, a, 4000, z)
        if not w: return
        X, Y = w[1:3]; Y = Y - 60 * np.sin(X / 420 + 6 * s.r(k, 1)); R = D / 2; Lc = D * 3.6; c = np.floor(X / Lc); u = X - (c + .5) * Lc; m = np.abs(Y) < R; s.v.add(w, .022, 2 * np.sqrt(np.maximum(R * R - Y * Y, 0))); s.v.add(w, .08, 1.6 * np.exp(-((np.abs(Y) - R) / max(.7, s.v.px * .7)) ** 2) + 1.4 * np.exp(-((np.abs(u) - Lc / 2) / max(.7, s.v.px * .7)) ** 2) * m)
        for ph in (0,):                                                                                 # ribbons wound along the wall
            f = X * 2 * math.pi / (D * 1.25) + ph; f = f + .55 * lattice_noise(X / 46, X * 0 + ph, 370 + k) + .8 * s.r(k, 3); yy = R * (.80 + .08 * lattice_noise(X / 21, X * 0 + ph, 372)) * np.sin(f); t = 4.4 * (.62 + .38 * np.cos(f)) * np.exp(-((Y - yy) / (D * .135 * (1 + .35 * lattice_noise(X / 7, X * 0 + ph, 374 + k))) / np.sqrt(.25 + np.cos(f) ** 2 * 1.6)) ** 4) * (np.abs(u) < Lc * .465) * m; s.v.add(w, .045, t, pig, .30); py = np.floor(f / .9); s.v.add(w, .16, 2.0 * np.exp(-((f - (py + .5) * .9) / .16) ** 2 - ((Y - yy) / 1.5) ** 2) * m)
        s.v.add(w, .035, ball(u, Y, 6.5, 4.5) * m)
    def colony(s, x, y, a, D, z, k, pig):
        w = s.v.at(x, y, a, D * .56, z)
        if not w: return
        X, Y = w[1:3]; R = D / 2; s.v.add(w, .0016, ball(X, Y, R)); n = int(260 * (D / 180) ** 2); g = math.pi * (3 - math.sqrt(5))
        for i in range(n): zz = 1 - 2 * (i + .5) / n; q = math.sqrt(1 - zz * zz) * R * .97; s.v.add(w, .05, ball(X - q * math.cos(i * g), Y - q * math.sin(i * g), 3.0), pig, .26 if zz > 0 else .17)
        for i in range(2 + int(4 * s.r(k, 2))): t, q = 6.28 * s.r(k, i, 3), R * .52 * math.sqrt(s.r(k, i, 4)); r = R * (.15 + .1 * s.r(k, i, 5)); b = ball(X - q * math.cos(t), Y - q * math.sin(t), r); s.v.add(w, .03, b, pig, .022); s.v.add(w, .05, 1.6 * soft(.42, .2, cells(X / 7, Y / 7, 380 + i)[0]) * (b > 3), pig, .22)
    def plate(s, x, y, a, D, z, k, pig):
        w = s.v.at(x, y, a, D * .6, z)
        if not w: return
        X, Y = w[1:3]; rings = 2 + int(3 * s.r(k, 1)); open_ = s.r(k, 2); R = D / 2; st = R / (rings + .5)
        for i in range(rings + 1):
            n = 1 if i == 0 else 5 * i + (i > 1) + (s.r(k, i, 3) > .6)
            for j in range(n):
                t = 2 * math.pi * (j + .3 * i + .22 * (s.r(k, i, j, 4) - .5)) / n; q2 = i * st * (1 + .10 * (s.r(k, i, j, 5) - .5)); dx, dy = X - q2 * math.cos(t), Y - q2 * math.sin(t); u, v = dx * math.cos(t) + dy * math.sin(t), dy * math.cos(t) - dx * math.sin(t); notch = np.abs(v) > (u - st * (.05 - .25 * open_)) * (.35 + .5 * open_) if i == rings else True; b = ball(u, v, st * (.58 - .10 * open_), st * (.56 - .12 * open_)) * notch; b = np.minimum(b, st * .5); s.v.add(w, .04, b); s.v.add(w, .02, b * (np.hypot(u + st * .08, v) < st * .42), pig, .20); s.v.add(w, .06, ball(u + st * .1, v, st * .13))
    def beads(s, x, y, a, D, z, k, pig):
        n = 40 + int(50 * s.r(k, 1)); w = s.v.at(x, y, a, n * D * .5, z)
        if not w: return
        X, Y = w[1:3]
        for i in range(n): u = (i - n / 2) * D * .92; v = 9 * D * math.sin(i * .11 + 5 * s.r(k, 2)) * math.sin(i * .043 + 2); big = (i + k) % 17 == 9; q = D * (.72 if big else .5); s.v.add(w, .05, ball(X - u, Y - v, q), None if big else pig, .22)
    def rod_(s, x, y, a, L, z, k, pig):
        w = s.v.at(x, y, a, L, z)
        if w: s.v.add(w, .05, rod(w[1], w[2], L * .5 - .35, .35))
    def copepod(s, x, y, a, L, z, k, pig):
        """Seen from above. Front shield, four plates that lap, a narrow tail part, a fork with plumes; one eye in the middle; feelers of 24 joints with hairs."""
        w = s.v.at(x, y, a, L * 1.25, z)
        if not w: return
        X, Y = w[1:3]; q, p = X / L, Y / L; hair = max(.0016, s.v.px / L * .55); thin = min(1, .0016 / hair) ** .7; line = lambda d, wd: np.exp(-(d / max(wd, hair)) ** 2) * min(1, wd / hair) ** .7
        half = np.interp(q, [-.34, -.30, -.20, -.05, .12, .24, .34, .385, .40], [.050, .085, .118, .140, .146, .128, .085, .040, 0]); inside = (q > -.34) & (q < .40) & (np.abs(p) < half); t = np.sqrt(np.clip(1 - (p / np.maximum(half, 1e-6)) ** 2, 0, 1)) * inside; s.v.add(w, .0028, t * L * .22 * (1 + .35 * fbm(X / (L * .03), Y / (L * .03), 395 + k, 4)), DUST, .0010, haze=.0008); s.v.add(w, .016, L * .060 * line(np.abs(p) - half, .006) * (q > -.34) * (q < .395))
        for c in (.03, -.075, -.165, -.245): s.v.add(w, .014, L * .030 * line(q - c + .30 * p * p, .0045) * inside); s.v.add(w, .004, L * .012 * soft(0, .035, q - c + .30 * p * p) * soft(.05, .03, q - c + .30 * p * p) * inside)
        u0 = -.34
        for i, (ln, wd) in enumerate(((.062, .046), (.050, .038), (.046, .034), (.040, .031))): m = (q < u0) & (q > u0 - ln) & (np.abs(p) < wd * (1 - .10 * np.abs((q - u0 + ln / 2) / ln * 2) ** 3)); s.v.add(w, .005, m * L * .05 * np.sqrt(np.clip(1 - (p / wd) ** 2, 0, 1)), DUST, .004); s.v.add(w, .013, L * .010 * (line(q - u0 + ln, .004) * (np.abs(p) < wd) + line(np.abs(p) - wd, .0035) * m)); u0 -= ln
        for e in (-1, 1):
            c = e * p - .019 - .10 * np.maximum(u0 - q, 0); s.v.add(w, .012, L * .013 * np.exp(-(c / .010) ** 4) * (q < u0) * (q > u0 - .055))
            for j in range(5): f = e * p - .020 - .008 * (j - 2) - np.maximum(u0 - .05 - q, 0) * (.10 + .20 * (j - 1)); s.v.add(w, .011, L * .016 * line(f, .0022) * (q < u0 - .05) * (q > u0 - .24 + .025 * abs(j - 2))); s.v.add(w, .005, L * .010 * line(f, .012) * (q < u0 - .06) * (q > u0 - .21 + .025 * abs(j - 2)) * (.5 + .5 * np.sin(q * 900 + 60 * f)))
            # feeler: out from the head, back along the body in a slack curve
            v = e * p - .05; arc = .335 + .10 * np.clip(v / .2, 0, 1) - .62 * np.maximum(v - .10, 0) ** 1.6; wd = np.interp(v, [0, .1, .5, .82], [.0125, .010, .0055, .0025]); on = (v > 0) & (v < .82); joint = .55 + .45 * np.abs(np.sin(v * math.pi / .034)) ** .35; s.v.add(w, .012, L * .034 * np.exp(-((q - arc) / np.maximum(wd, hair)) ** 4) * on * joint)
            near = np.round(v / .034) * .034; hl = .045 + .055 * ((np.round(v / .034).astype(int) % 5) == 2); g = arc - q; s.v.add(w, .009, L * .012 * line(v - near + .35 * g, .0014) * on * (g > 0) * (g < hl))
            for j in range(4): bx, by = .20 - .075 * j, .105 - .008 * j; g = e * p - by; s.v.add(w, .012, L * .030 * np.exp(-((q - bx + .8 * g + 2.0 * g * g) / .0075) ** 4) * (g > 0) * (g < .12 - .012 * j)); s.v.add(w, .007, L * .010 * (np.cos(g * 520) > .2) * (g > .04) * (g < .125 - .012 * j) * (q - bx + .8 * g + 2 * g * g < 0) * (q - bx + .8 * g + 2 * g * g > -.030))
        gut = np.exp(-((p + .010 * np.sin(q * 16)) / (.018 + .012 * np.sin(q * 23) ** 2)) ** 4) * (q < .25) * (q > -.33); s.v.add(w, .004, gut * L * .05, np.array([.30, .40, .9]), .008); s.v.add(w, .004, L * .030 * gut * np.clip(fbm(X / (L * .02), Y / (L * .02), 390 + k, 3), 0, 1), np.array([.55, .35, .95]), .05)
        oil = ball(q - .02, p - .035, .16, .022) * L * .5; s.v.add(w, .010, oil, RED, .010)                      # its winter store, a sack of red-gold wax
        for (dx, dy) in ((.352, -.008), (.352, .008), (.362, 0)): s.v.add(w, .02, ball(q - dx, p - dy, .0065) * L, np.array([.35, .80, .85]), .10)
def rod_curve(X, Y, x0, y0, bend, L, r):
    """A horn that starts at x0, y0, runs away from the middle and curves; tapers to a point."""
    sg = 1 if x0 > 0 else -1; u = sg * (X - x0); v = Y - y0 - bend * (np.maximum(u, 0) * .55 + 0); w = r * np.clip(1 - u / L, .12, 1); return 2 * np.sqrt(np.maximum(w * w - v * v, 0)) * (u > -r) * (u < L)
def scatter(th, place, field, seed, W, H, deep, only=None, more=1.):
    """Who is here: numbers from the place's own table, a Poisson draw a kind, seats by seed. Kinds that would touch are moved on."""
    vol = field * field * H / W * deep * 2 * 1e-9 * 1e3; seats = []; n = 0                                                                  # ul
    for i, (name, K) in enumerate(KINDS.items()):
        if only and name not in only: continue
        mean = K[place] * vol * 1e3 * more; c, p, u = 0, math.exp(-min(mean, 500)), u01(seed, i, 0); s = p
        while u > s and c < 400: c += 1; p *= mean / c; s += p
        for j in range(c):
            size = K['size'][0] + (K['size'][1] - K['size'][0]) * u01(seed, i, j, 1)
            for t in range(12):
                x, y = (u01(seed, i, j, t, 2) - .5) * field, (u01(seed, i, j, t, 3) - .5) * field * H / W
                if all(math.hypot(x - a, y - b) > .55 * (size + q) for a, b, q in seats) or size < 6: break
            if size > 6: seats.append((x, y, size))
            n += 1; th.put(name, x, y, 6.2832 * u01(seed, i, j, 4), size, (u01(seed, i, j, 5) - .5) * 2 * deep, n)
    return seats
