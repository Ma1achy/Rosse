"""The sea ladder: a hand's breadth of sunlit sea, a grazer, the grass of the sea, one diatom's glass, the bacteria on it, a virus, water with its salt, one molecule, a proton. sea.py <out> [w h]"""
import math, os, subprocess, sys
import numpy as np
import dense, label, matter
from scope import *; from small_life import *
from quartz import ink
SEED = 31
def plane(field, W, H): return np.meshgrid((np.arange(W) + .5 - W / 2) * field / W, (H / 2 - np.arange(H) - .5) * field / W)
def open_water(field, W, H):
    """Clear green-blue water lit from above: the path of light through it sets the colour; specks and small beasts drift at all depths, sharp only near the plane of focus."""
    x, y = plane(field, W, H); u, v = x / field, y / field; sun = np.exp(-((u + .16) ** 2 / .05 + (v - .52) ** 2 / .11)); base = np.stack([.012 + .10 * sun ** 1.4, .105 + .50 * sun + .10 * v, .165 + .52 * sun + .12 * v], -1)
    ang = np.arctan2(u + .16, .95 - v); ray = np.maximum(0, fbm(ang * 26, np.full_like(ang, .5), 401, 3)) * np.exp(-(.5 - v) * 1.3); base = base * (1 + .55 * ray[..., None]); a = base
    for i in range(1500):
        z = (u01(SEED, i, 3) - .5) * 2; sx, sy = (u01(SEED, i, 1) - .5) * 1.06, (u01(SEED, i, 2) - .5) * 1.06 * H / W; R = (60 + 520 * u01(SEED, i, 4) ** 7) / field; bl = abs(z) ** 1.3 * .012 + .6 / W; r = math.hypot(R, bl); X0, X1 = int((sx - 3 * r + .5) * W), int((sx + 3 * r + .5) * W) + 2; Y0, Y1 = int((.5 * H / W - sy - 3 * r) * W), int((.5 * H / W - sy + 3 * r) * W) + 2; X0, Y0 = max(X0, 0), max(Y0, 0)
        if X0 >= min(X1, W) or Y0 >= min(Y1, H): continue
        uu, vv = u[Y0:Y1, X0:X1] - sx, v[Y0:Y1, X0:X1] - sy; q = np.hypot(uu, vv * (1 + .8 * u01(SEED, i, 5))) + R * .35 * lattice_noise(uu / R, vv / R, 402 + i); g = soft(R + bl, max(R - bl, 0), q) * min(1, (R / r) ** 2 * 1.6); a[Y0:Y1, X0:X1] += (g * (.35 + .75 * sun[Y0:Y1, X0:X1]))[..., None] * np.array([.72, .82, .74]) * .75
    v2 = View(field, W, H, na=.05, planes=1); th = Things(v2, 9)
    for i in range(9): th.put('copepod', (u01(SEED, i, 11) - .5) * field * .9, (u01(SEED, i, 12) - .5) * field * .62, 6.28 * u01(SEED, i, 13), 1100 + 900 * u01(SEED, i, 14), 0, 40 + i)
    th.put('copepod', 0, 0, .35, 1450, 0, 1); lum = np.stack([blur(v2.haze[0] + .02 * v2.phase[0], .6)] * 3, -1); a = a + (1 - np.exp(-lum * .8)) * np.array([.9, .72, .6]) * (.35 + .6 * sun)[..., None]
    # a comb jelly, all but clear: bent light at its rim and eight rows of beating combs
    jx, jy, an = u - .235, v + .10, -.35; p, q = jx * math.cos(an) + jy * math.sin(an), jy * math.cos(an) - jx * math.sin(an); w = .058 * np.sqrt(np.clip(1 - (p / .105) ** 2, 0, 1)); m = np.abs(q) < w; rim = np.exp(-((np.abs(q) - w) / .0025) ** 2) * (np.abs(p) < .105); glow = rim * .35 + m * (.05 + .10 * (np.abs(q) / (w + 1e-6)) ** 4)
    for k in range(5): qq = w * math.sin((k - 2) * .62); row = np.exp(-((q - qq) / .0017) ** 2) * (np.abs(p) < .085); beat = .5 + .5 * np.sin(p * 900 + 2 * np.sin(p * 40) + k); hue = p * 60 + k * .8; a += (row * beat ** 2 * .5)[..., None] * np.stack([.5 + .5 * np.sin(hue), .5 + .5 * np.sin(hue + 2.1), .5 + .5 * np.sin(hue + 4.2)], -1)
    gut = np.exp(-((q / .008) ** 2 + ((p + .01) / .055) ** 2)); a += (glow + gut * .12)[..., None] * np.array([.55, .8, .85]) * (.5 + sun[..., None]); a = 1 - np.exp(-a * 1.5); return np.clip(a, 0, 1) ** (1 / 1.55)
def plankton(field, W, H, mode, list_, n_whip, na, deep, gain, bits=60, bact=0):
    v = View(field, W, H, na=na, planes=5, deep=deep); th = Things(v, 13)
    for i, (k, x, y, a, s, z) in enumerate(list_): th.put(k, x, y, a, s, z, i + 1)
    for i in range(n_whip): th.put('whip', (u01(16, i, 1) - .5) * field, (u01(16, i, 2) - .5) * field * .75, 6.28 * u01(16, i, 3), None, (u01(16, i, 4) - .5) * 2 * deep, 100 + i)
    for i in range(bact): th.put('rod', (u01(17, i, 1) - .5) * field, (u01(17, i, 2) - .5) * field * .75, 6.28 * u01(17, i, 3), None, (u01(17, i, 4) - .5) * 2 * deep, 500 + i)
    from pond import dirt
    dirt(v, 19, bits, (field / 900, field / 90)); return v.picture(mode, per=520, gain=gain)
def noise2(X, Y, p): return fbm(X / 30, Y / 30, 417, 2)
def glass(x, y, px):
    """Height of a centric diatom's valve, um, and its order of pores: chambers 2 um apart, in each floor a sieve of pores .25 um wide .4 apart, in each of those a skin of 50 nm holes (SEARCH). The middle is 31 um down and left."""
    X, Y = x + 27., y + 15.; r = np.hypot(X, Y); th = np.arctan2(Y, X); p = 2.0; d1, d2, I, J, vx, vy = cells(X / p + .5 * noise2(X, Y, p), Y / p + .4 * noise2(Y, X + 50, p), 411, .30, True); wall = (d2 - d1) * p * .5; bowl = soft(.10, .34, wall); h = 1.5 * np.cos(r / 52 * 1.5) - .85 * bowl + .035 * fbm(x / .7, y / .7, 413, 5, px / .7) - .7 * (vhash(I, J, 419) < .035) * bowl
    if px < .12: a = vhash(I, J, 415) * 3.14; u, v = vx * p, vy * p; q = .40; row = np.round(v / (q * .866)); sx = u - (np.round(u / q - .5 * (row % 2)) + .5 * (row % 2)) * q; sy = v - row * q * .866; s = np.hypot(sx, sy); hole = soft(.135, .105, s) * (np.hypot(u, v) < .86) * bowl; h = h + .20 * (bowl > .6) * (1 - hole) * soft(.86, .80, np.hypot(u, v)) * 1.; 
    if px < .012: q2 = .10; row = np.round(sy / (q2 * .866)); ax = sx - (np.round(sx / q2 - .5 * (row % 2)) + .5 * (row % 2)) * q2; ay = sy - row * q2 * .866; h = h - .05 * hole * 0 + .16 * hole * (1 - soft(.029, .022, np.hypot(ax, ay)))
    rim = soft(43.5, 44.2, r); h = h - 9 * soft(44.8, 47, r) + .5 * np.exp(-((r - 44.3) / .5) ** 2)
    k = np.floor(th / (2 * math.pi) * 90); at = (th - (k + .5) * 2 * math.pi / 90) * 42.6; h = h + 1.0 * soft(.42, .30, np.hypot(at, (r - 42.6))) - .8 * soft(.17, .12, np.hypot(at, r - 42.6)); return h
def on_glass(field, W, H, seed=3):
    x, y = plane(field, W, H); px = field / W; h = glass(x, y, px)
    for i in range(34):
        bx, by = (u01(SEED, 21, i, 1) - .5) * 26, (u01(SEED, 21, i, 2) - .5) * 20; a = 6.28 * u01(SEED, 21, i, 3); L, R = .10 + .30 * u01(SEED, 21, i, 4) ** 1.5, .13 + .09 * u01(SEED, 21, i, 5)
        if i == 0: bx, by, a, L, R = .15, .1, .50, .33, .13
        X, Y = (x - bx) * math.cos(a) + (y - by) * math.sin(a), (y - by) * math.cos(a) - (x - bx) * math.sin(a); Y = Y - (.5 * (u01(SEED, 21, i, 6) - .2) if i else .38) * X * X; d2 = np.maximum(np.abs(X) - L, 0) ** 2 + Y * Y; top = 1.5 * np.cos(np.hypot(bx + 27, by + 15) / 52 * 1.5); q = top + .10 + np.sqrt(np.maximum(R * R - d2, 0)) + .010 * fbm(X / .05, Y / .05, 431, 3, px / .05); h = np.where(d2 < R * R, np.maximum(h, q), h)
    for i in range(9):                                                                                         # slime, dried to threads
        a = 3.14 * u01(SEED, 22, i, 1); o = (u01(SEED, 22, i, 2) - .5) * 24; l = x * math.cos(a) + y * math.sin(a); c = x * math.sin(a) - y * math.cos(a) - o - .9 * fbm(l / 3.1, l * 0 + i, 460, 4); w = (.012 + .022 * u01(SEED, 22, i, 3)) * (1 + .5 * lattice_noise(l / .5, l * 0 + i, 462)); h = np.maximum(h, np.where(np.abs(c) < w, 1.5 * np.cos(np.hypot(x + 27, y + 15) / 52 * 1.5) + .02 + np.sqrt(np.maximum(w * w - c * c, 0)), -99))
    return relief(h, px, 130, seed)
def in_ice(field_nm, W, H, seed=7):
    """Frozen sea water under electrons: a small curved bacterium, its two skins, its ribosomes, its thread; viruses beside it. Loss of electrons by path, blurred by the few that may be spent."""
    x, y = plane(field_nm, W, H); px = field_nm / W; g = np.random.Generator(np.random.PCG64(seed)); f = .10 * fbm(x / 300, y / 300, 441, 3)
    c, s = math.cos(.5), math.sin(.5); X, Y = (x + 40) * c + (y + 30) * s, (y + 30) * c - (x + 40) * s; Y = Y - 60 * (X / 400) ** 2 + 20; L, R = 330., 118.; d = np.hypot(np.maximum(np.abs(X) - L, 0), Y); out = soft(R + px, R - px, d); th = np.sqrt(np.maximum(R * R - d * d, 0)) / R; f += out * (.18 + .30 * th); mem = lambda r, w, a: a * np.exp(-((d - r) / math.hypot(w, px * .6)) ** 2) * min(1, w / (px * .6)); f += mem(R, 2.2, .75) + mem(R - 5, 2.2, .55) + mem(R - 26, 2.2, .75) + mem(R - 31, 2.2, .55) - .10 * soft(R - 30, R - 27, d) * out
    ins = d < R - 38
    k1, k2, I, J, vx, vy = cells(X / 23, Y / 23, 443, .95); on = vhash(I, J, 445) < .62; rib = np.exp(-(k1 * 23 / 9.5) ** 4) * on * (vhash(I, J, 446) * .5 + .5) * ins * (np.hypot(X / 210, Y / 46) + .3 * fbm(X / 60, Y / 40, 447, 2) > .85); f += .62 * rib; f += .22 * ins * np.abs(fbm(X / 9, Y / 9, 448, 3, px / 9)) + ins * (np.hypot(X / 210, Y / 46) < .8) * .18 * np.abs(np.sin(X / 7 + 3 * fbm(X / 50, Y / 50, 449, 2)))
    for (gx, gy, r) in ((180., 10., 30.), (-215., 25., 26.)): f += -.25 * soft(r, r - 3, np.hypot(X - gx, Y - gy)) * 1.4                # store of carbon, pale
    for (vx0, vy0, a0) in ((0., 0., 0.), (430., -260., 2.1), (-470., 300., 4.0), (330., 330., .8), (-420., -330., 5.2), (150., 318., 2.9)):
        if (vx0, vy0) == (0., 0.): vx0, vy0, a0 = 395., 60., 1.0
        u, v = (x - vx0) * math.cos(a0) + (y - vy0) * math.sin(a0), (y - vy0) * math.cos(a0) - (x - vx0) * math.sin(a0); hexa = np.maximum(np.abs(v) * .866 + np.abs(u) * .5, np.abs(u)); f += .52 * soft(28, 26, hexa) + .35 * np.exp(-((hexa - 27) / 2.5) ** 2) + .10 * soft(24, 22, hexa) * np.sin(np.hypot(u, v) / 25 * 2 * math.pi * 10 / 2) * (px < 1.2); f += .50 * soft(5.5, 4, np.abs(v)) * (u < -25) * (u > -40)
    img = np.exp(-.55 * blur(f, 1.2 / px)); img = blur(counts(img, 16 * min(px * px, 6), seed), max(.8, 1.1 / px)); m = np.median(img); sd = img.std(); return np.clip(.62 + (img - m) / sd * .17, 0, 1)[..., None] * np.ones(3)
def phage(field_nm, W, H, seed=9):
    """One virus, stained with a heavy salt that fills what is not protein (bright on dark). Head of twenty faces, stub of a tail."""
    x, y = plane(field_nm, W, H); px = field_nm / W; a = -.25; u, v = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a); v = v - 8; hx = np.maximum(np.maximum(np.abs(u) * .866 + np.abs(v) * .5, np.abs(v)), 0); f = soft(29.5, 27.5, hx) * (.74 + .10 * np.exp(-((hx - 26) / 2.2) ** 2)); k1, *_ = cells(u / 6.4, v / 6.4, 451, .35, True); f *= .84 + .16 * soft(.42, .2, k1); f *= 1 + .16 * np.where(np.abs(u) * 1.15 < 16 - np.abs(v + 2), .7, np.where(v > np.abs(u) * .5, 1., np.where(u < 0, .2, -1.)))      # each face of the shell takes the stain by its slope
    for (yy, w0, h0, b0) in ((-31.5, 7.5, 3.2, .80), (-37.5, 5.2, 3.4, .72), (-43.5, 3.0, 3.6, .66)): f = np.maximum(f, b0 * soft(w0 + .7, w0 - .7, np.abs(u) + .5 * np.abs(v - yy)) * soft(h0 + .6, h0 - .6, np.abs(v - yy)))     # a tail too short to bend, as on most viruses of the open sea
    for e in (-1, 1):
        for q, (ex, ey) in enumerate(((21, -40), (17, -49), (24, -30))): ax, ay = 6., -35.; dx, dy = ex - ax, ey - ay; t = np.clip(((e * u - ax) * dx + (v - ay) * dy) / (dx * dx + dy * dy), 0, 1); sag = 2.2 * np.sin(t * math.pi) * (1 if q else -1); f = np.maximum(f, (.42 + .12 * t) * np.exp(-(np.hypot(e * u - ax - t * dx, v - ay - t * dy - sag) / 1.5) ** 2))
    f = f * (1 + .16 * fbm(x / 5, y / 5, 456, 3))
    pool = 1 - .50 * np.exp(-np.maximum(hx - 29, 0) / (9 + 5 * np.clip(fbm(x / 40, y / 40, 457, 2), -1, 1))) * (hx > 28); bg = (.36 + .10 * fbm(x / 50, y / 50, 453, 4)) * pool; g = np.maximum(bg, f) + .05 * fbm(x / 2.2, y / 2.2, 455, 3, px / 2.2); g = counts(blur(g, .9 / px), 260 * min(1, px * px * 5), seed); g = blur(g, .5 / px); return np.clip(g * 1.02, 0, 1)[..., None] * np.ones(3)
def brine(ions=2, seed=1, sweeps=1200):
    b = os.path.join(dense.HERE, 'draw', 'bin', 'water'); r = subprocess.run([b, '6', str(ions), str(sweeps), str(seed)], capture_output=True, text=True, check=True).stdout.split('\n'); L = float(r[0].split()[1]); E, P = [], []
    for l in r[1:]:
        if l: q = l.split(); E.append(matter.IX[q[0]]); P.append([float(v) for v in q[1:]])
    return L, np.array(E), np.array(P)
def tile(L, E, P, n=1): S = [(i, j, k) for i in range(-n, n + 1) for j in range(-n, n + 1) for k in range(-n, n + 1)]; return np.concatenate([E] * len(S)), np.concatenate([P + np.array(s) * L for s in S])
def stages(w, h, q=1., tmp=None):
    yield .11, 'light, camera, under water', 'sunlit sea: a comb jelly among drifting crumbs', open_water(110000., w, h)
    yield 3.1e-3, 'light, dark field', 'a copepod, the commonest animal there is, among what it eats', plankton(3100., w, h, 'dark', [('copepod', 60, -30, .42, 1480, 0), ('horned', 950, -650, .4, 160, 0), ('horned', -1150, 800, 2., 150, 6), ('centric', 1150, 650, 0, 100, 0)] + [(('pennate', 'chain', 'centric', 'armoured')[i % 4], (u01(3, i, 1) - .5) * 3000, (u01(3, i, 2) - .5) * 2300, 6.3 * u01(3, i, 5), (90, 20, 70, 40)[i % 4], (u01(3, i, 4) - .5) * 60) for i in range(44)], 40, .3, 45, 2.6, 160)
    L = [('centric', 0, 0, 0, 92, 0), ('chain', -215, 95, .4, 21, 0), ('chain', 210, 150, -.5, 17, 5), ('horned', 190, -110, .9, 150, 0), ('pennate', -90, -170, .5, 92, 0), ('pennate', 70, 190, 2.2, 78, -6), ('armoured', -130, -45, 1.8, 40, 0), ('armoured', 105, 60, 3.3, 34, 5), ('ciliate', -270, -120, 2.7, 95, 4), ('chain', 40, -215, 2.9, 14, -4)]
    yield 640e-6, 'light, dark field', 'the pasture of the sea: diatoms and armoured swimmers', plankton(640., w, h, 'dark', L, 60, .5, 16, 2.0, 120, 500)
    yield 150e-6, 'light, dark field', 'the diatom in the middle: a glass box with a green-gold life in it', plankton(150., w, h, 'dark', L, 5, .95, 10, 1.5, 50, 420)
    yield 26e-6, 'electrons, scanning (SEM)', 'its glass, emptied: chamber by chamber', on_glass(26., w, h)
    yield 3.6e-6, 'electrons, scanning (SEM)', 'a sieve in each chamber; a bacterium at home on it', on_glass(3.6, w, h)
    yield 1.25e-6, 'electrons, through ice (cryo-EM)', 'a bacterium of the open sea, and the viruses that hunt it', in_ice(1250., w, h)
    yield 150e-9, 'electrons, heavy-metal stain (TEM)', 'one of those viruses: a head, a stub of a tail', phage(150., w, h)
    B, E, P = brine(); na = P[np.nonzero(E == matter.IX['Na'])[0][0]]; P = (P - na + B / 2) % B - B / 2; f = 14.; q = P[E == matter.IX['O']]; q = q[np.argsort(np.sum(q ** 2, 1))[:6]]; e1 = q[0] / np.linalg.norm(q[0]); q1 = min(q[1:], key=lambda v: abs(v @ e1) / np.linalg.norm(v)); e2 = q1 - e1 * (q1 @ e1); e2 /= np.linalg.norm(e2); ET, PT = tile(B, E, P); PT = PT @ np.array([e1, e2, np.cross(e1, e2)]).T; near = np.abs(PT[:, 2]) < 1.5; ET, PT = ET[near], PT[near]; a = np.log1p(dense.project(ET, PT, f, w, h, eye=30, fade=.15) / .5); yield f * 1e-10, 'drawn: density of electrons, computed', 'sea water, a cut 0.3 nm thick, one instant: sodium among water', ink(a, np.percentile(a, 99.8))
    O = np.nonzero(E == matter.IX['O'])[0]; o = O[np.argmin(np.sum(P[O] ** 2, 1))]; me = P[o]; k = [o, o + 1, o + 2]; R = P[k] - me; e1 = R[1] + R[2]; e1 /= np.linalg.norm(e1); e2 = R[1] - R[2]; e2 -= e1 * (e2 @ e1); e2 /= np.linalg.norm(e2); M = np.array([e2, -e1, np.cross(e2, -e1)]); f = 4.2; a = np.log1p(dense.project(E[k], R @ M.T + [0, .25, 0], f, w, h) / .12); yield f * 1e-10, 'drawn: density of electrons, computed', 'one of those waters: two hydrogens sunk in the oxygen', ink(a, np.percentile(a, 99.9))
    hh = (R @ M.T)[1]; f = .62; a = dense.project(E[k], R @ M.T - hh, f, w, h); a = np.log(a / a.min()); yield f * 1e-10, 'drawn: density of electrons, computed', 'one of its hydrogens: a small peak on the slope of the oxygen (up left)', ink(a)
    f = 4.; a = dense.nucleus('H', f, w, h); yield f * 1e-15, 'drawn: charge, as measured by scattered electrons', 'in that peak: one proton. No edge; what is inside is not a picture', ink(a)
if __name__ == '__main__':
    out = sys.argv[1]; w, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (400, 300); os.makedirs(out, exist_ok=True); L = [label.label(a, f, t, s) for f, t, s, a in stages(w, h)]; label.names(L[8], [(0, 0, 'Na')], 14.); label.grid(L, 4).save(out + '/ladder-sea.png')
