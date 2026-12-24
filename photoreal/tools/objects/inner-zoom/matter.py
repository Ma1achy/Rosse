"""What a thing ends in: atoms by place, from the thing's own make-up. Lengths in angstrom. Every list is [(element, x, y, z)].
quartz, ice, halite, iron, graphene: published cells. chlorophyll a: its bond graph, laid out by springs. siloxane: chains by bond lengths and angles. water: draw/water.cpp."""
import math, os, sys, functools
import numpy as np
def h32(*w):
    """The hash of z.h and num.ts."""
    M = 0xffffffff; h = 0x9e3779b9
    for v in w: h = (h ^ (int(v) & M)) * 0x85ebca6b & M; h ^= h >> 13; h = h * 0xc2b2ae35 & M; h ^= h >> 16
    h = (h ^ (h >> 15)) * 0x2c1b3c6d & M; return h ^ (h >> 13)
def u01(*w): return (h32(*w) + .5) / 4294967296
EL = ['H', 'He', 'C', 'N', 'O', 'Na', 'Mg', 'Si', 'S', 'Cl', 'Fe']; IX = {e: i for i, e in enumerate(EL)}
# ---- crystals: cell rows and places as shares of the cell
def hexcell(a, c): return np.array([[a, 0, 0], [-a / 2, a * math.sqrt(3) / 2, 0], [0, 0, c]])
def quartz():
    """Left alpha quartz, P3_2 21, a 4.9137, c 5.4047 (SEARCH); Si x .4697, O .4135 .2669 .1191."""
    out = []; turn = [lambda x, y, z: (x, y, z), lambda x, y, z: (-y, x - y, z + 2 / 3), lambda x, y, z: (-x + y, -x, z + 1 / 3)]; ops = turn + [lambda x, y, z, f=f: f(x - y, -y, -z) for f in turn]
    for e, p in (('Si', (.4697, 0, 0)), ('O', (.4135, .2669, .1191))):
        for f in ops:
            q = np.mod(np.round(np.array(f(*p)), 9), 1)
            if not any(e == a and np.allclose((q - b + .5) % 1 - .5, 0, atol=1e-6) for a, b in out): out.append((e, q))
    return hexcell(4.9137, 5.4047), out
def halite(): a = 5.6402; f = [(0, 0, 0), (.5, .5, 0), (.5, 0, .5), (0, .5, .5)]; return np.eye(3) * a, [('Na', np.array(p)) for p in f] + [('Cl', (np.array(p) + [.5, 0, 0]) % 1) for p in f]
def iron(): return np.eye(3) * 2.8665, [('Fe', np.zeros(3)), ('Fe', np.full(3, .5))]
def graphene(): return hexcell(2.46, 6.7), [('C', np.array([1 / 3, 2 / 3, 0])), ('C', np.array([2 / 3, 1 / 3, 0]))]
def fill(cell, lo, hi):
    """All atoms of a crystal with lo <= x < hi."""
    A, base = cell; inv = np.linalg.inv(A); c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) @ inv; a, b = np.floor(c.min(0)).astype(int) - 1, np.ceil(c.max(0)).astype(int) + 1
    G = np.stack(np.meshgrid(*[np.arange(a[i], b[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3); E, P = [], []
    for e, f in base: p = (G + f) @ A; k = np.all((p >= lo) & (p < hi), 1); P.append(p[k]); E.append(np.full(k.sum(), IX[e]))
    return np.concatenate(E), np.concatenate(P)
def ice(n=(4, 3, 3), seed=1):
    """Ice Ih in a box that repeats: oxygens of the published cell (a 4.518, c 7.356), hydrogens free but for the ice rules, reached by turning closed rings of bonds. Returns box, elements, places."""
    a, c = 4.518, 7.356; box = np.array([a * n[0], a * math.sqrt(3) * n[1], c * n[2]]); z = .0622; O = []
    for i in range(n[0]):
        for j in range(n[1]):
            for k in range(n[2]):
                for sx, sy in ((0, 0), (.5, .5)):
                    for (u, v, w) in ((0, 1 / 3, z), (0, 1 / 3, .5 - z), (.5, 1 / 6, -z), (.5, 1 / 6, .5 + z)): O.append((np.array([(i + u + sx) * a, (j + v + sy) * a * math.sqrt(3), (k + w) * c])) % box)
    O = np.array(O); N = len(O); d = O[None] - O[:, None]; d -= box * np.round(d / box); r = np.linalg.norm(d, axis=2); nb = [[j for j in range(N) if j != i and r[i, j] < 3.0] for i in range(N)]; assert all(len(q) == 4 for q in nb), 'each oxygen needs four neighbours'
    # every bond points one way: two out of each oxygen. Start from any walk through all bonds (each vertex has four), then turn seeded rings
    out = [set() for _ in range(N)]; used = set()
    for s in range(N):
        while True:
            x = s; moved = False
            while True:
                t = [y for y in nb[x] if (min(x, y), max(x, y)) not in used]
                if not t: break
                y = t[h32(seed, x, len(used)) % len(t)]; used.add((min(x, y), max(x, y))); out[x].add(y); x = y; moved = True
            if not moved: break
    assert all(len(q) == 2 for q in out)
    for t in range(6 * N):
        x = h32(seed, t, 5) % N; path = [x]
        while True:
            y = sorted(out[path[-1]])[h32(seed, t, len(path), 6) % 2]
            if y in path: ring = path[path.index(y):] + [y]; break
            path.append(y)
        for p, q in zip(ring[:-1], ring[1:]): out[p].discard(q)
        for p, q in zip(ring[:-1], ring[1:]): out[q].add(p)
    E, P = [IX['O']] * N, list(O)
    for i in range(N):
        for j in out[i]: E.append(IX['H']); P.append((O[i] + d[i, j] / r[i, j] * .985) % box)
    return box, np.array(E), np.array(P)
# ---- chlorophyll a from its bonds
def chlorophyll():
    """C55 H72 Mg N4 O5. The ring is laid flat from the known distances of its atoms to the metal; the rest hangs on by its bonds and is relaxed by springs on bond lengths and on next-but-one distances."""
    P, E, B = {}, {}, []
    def ring(t, *a):
        for name, r, ang in a: P[name] = np.array([r * math.cos(math.radians(t + ang)), r * math.sin(math.radians(t + ang)), 0.]); E[name] = 'N' if name[0] == 'N' else 'C'
    P['Mg'] = np.array([0., 0, .1]); E['Mg'] = 'Mg'; four = [('NA', 1, 2, 3, 4), ('NB', 6, 7, 8, 9), ('NC', 11, 12, 13, 14), ('ND', 16, 17, 18, 19)]
    for q, (n, a, b, c, d) in enumerate(four): ring(90 * q, (n, 2.07, 0), (f'C{a}', 3.05, -21), (f'C{b}', 4.28, -9.2), (f'C{c}', 4.28, 9.2), (f'C{d}', 3.05, 21)); B += [('Mg', n), (n, f'C{a}'), (n, f'C{d}'), (f'C{a}', f'C{b}'), (f'C{b}', f'C{c}'), (f'C{c}', f'C{d}')]
    for q, m in enumerate((5, 10, 15, 20)): ring(90 * q + 45, (f'C{m}', 3.42, 0)); B += [(f'C{m}', f'C{m - 1}'), (f'C{m}', f'C{m + 1 if m < 20 else 1}')]
    def add(new, el, to, out=1.5, up=0., side=0.):
        v = P[to].copy(); w = v / (np.linalg.norm(v) + 1e-9); s = np.array([-w[1], w[0], 0]); d = w + s * side + np.array([0, 0, up]); P[new] = v + d / np.linalg.norm(d) * out; E[new] = el; B.append((to, new))
    for c, m in ((2, 'M2'), (7, 'M7'), (12, 'M12')): add(m, 'C', f'C{c}')
    add('M18', 'C', 'C18', up=.8); add('V1', 'C', 'C3'); add('V2', 'C', 'V1', 1.34, side=.9); add('E1', 'C', 'C8'); add('E2', 'C', 'E1', up=1.2)
    add('K1', 'C', 'C13', side=.9); add('OK', 'O', 'K1', 1.22); add('K2', 'C', 'C15'); B.append(('K1', 'K2')); add('K3', 'C', 'K2', up=1.); add('O31', 'O', 'K3', 1.21, side=.9); add('O32', 'O', 'K3', 1.34, up=.6); add('MO', 'C', 'O32', 1.44, up=.2)
    add('P1', 'C', 'C17', up=-1.); add('P2', 'C', 'P1'); add('P3', 'C', 'P2'); add('OP1', 'O', 'P3', 1.21, side=1.); add('OP2', 'O', 'P3', 1.34, side=-.6); prev = 'OP2'
    for i in range(1, 17):
        add(f'F{i}', 'C', prev, 1.44 if i == 1 else 1.52, up=(.5 if i % 2 else -.5) - .25, side=.25 * math.sin(i * .9)); prev = f'F{i}'
        if i in (3, 7, 11, 15): add(f'FM{i}', 'C', f'F{i}', 1.52, up=1.2 if i % 2 else -1.2, side=1)
    names = list(P); ix = {n: i for i, n in enumerate(names)}; heavy = {'C5', 'C10', 'C20'}; H = {'C5': 1, 'C10': 1, 'C20': 1, 'V1': 1, 'V2': 2, 'E1': 2, 'E2': 3, 'M2': 3, 'M7': 3, 'M12': 3, 'M18': 3, 'K2': 1, 'MO': 3, 'C17': 1, 'C18': 1, 'P1': 2, 'P2': 2, 'F2': 1, 'F3': 0, 'F7': 1, 'F11': 1, 'F15': 1, 'F16': 3}
    for i in range(1, 17): H.setdefault(f'F{i}', 2)
    for i in (3, 7, 11, 15): H[f'FM{i}'] = 3
    k = 0
    for n, m in H.items():
        for j in range(m): k += 1; add(f'H{k}', 'H', n, 1.09, up=(u01(77, k) - .5) * 2.4 if n not in heavy else 0, side=(u01(78, k) - .5) * 2.4 if n not in heavy else 0)
    names = list(P); ix = {n: i for i, n in enumerate(names)}; X = np.array([P[n] for n in names]); el = [E[n] for n in names]; I = np.array([(ix[a], ix[b]) for a, b in B]); keep = np.array([n == 'Mg' or n[0] == 'N' or (n[0] == 'C' and n[1:].isdigit()) for n in names])
    def want(a, b):
        s = {el[a], el[b]}; n = {names[a], names[b]}
        if 'H' in s: return 1.09
        if keep[a] and keep[b]: return float(np.linalg.norm(X[a] - X[b]))
        if s == {'C', 'O'}: return 1.22 if n & {'OK', 'O31', 'OP1'} else 1.34 if n & {'K3', 'P3'} else 1.45
        return 1.34 if n in ({'V1', 'V2'}, {'F2', 'F3'}) else 1.52
    L = np.array([want(a, b) for a, b in I]); nb = [[] for _ in names]
    for a, b in I: nb[a].append(b); nb[b].append(a)
    flat = {n for n in names if n in ('V1', 'V2', 'K1', 'K3', 'P3', 'F2', 'F3') or keep[ix[n]]}; T, TL = [], []
    for c in range(len(names)):
        for i, a in enumerate(nb[c]):
            for b in nb[c][i + 1:]:
                if keep[a] and keep[b]: continue
                ang = 122 if names[c] in flat and names[c] not in ('C17', 'C18') else 110.5
                if names[c] == 'K1' and {names[a], names[b]} == {'C13', 'K2'} or names[c] == 'K2' and {names[a], names[b]} == {'C15', 'K1'}: ang = 106
                la, lb = want(a, c), want(b, c); T.append((a, b)); TL.append(math.sqrt(la * la + lb * lb - 2 * la * lb * math.cos(math.radians(ang))))
    T = np.array(T); TL = np.array(TL); X0 = X.copy(); n = len(names); near = np.zeros((n, n), bool); near[I[:, 0], I[:, 1]] = near[T[:, 0], T[:, 1]] = True; near |= near.T | np.eye(n, dtype=bool)
    for step in range(5000):
        F = np.zeros_like(X)
        for J, W, k in ((I, L, .35), (T, TL, .16)): v = X[J[:, 1]] - X[J[:, 0]]; r = np.linalg.norm(v, axis=1); f = (k * (r - W) / r)[:, None] * v; np.add.at(F, J[:, 0], f); np.add.at(F, J[:, 1], -f)
        if step % 2 == 0 and step < 4600: v = X[None] - X[:, None]; r = np.linalg.norm(v, axis=2) + np.eye(n) * 9; q = np.where((r < 2.5) & ~near, (r - 2.5) / r * .08, 0); F += (q[:, :, None] * v).sum(1)
        F[keep] = 0; X = X + F
    return np.array([IX[e] for e in el]), X, {'bond error': float(np.abs(np.linalg.norm(X[I[:, 1]] - X[I[:, 0]], axis=1) - L).max())}
# ---- siloxane: -Si(CH3)2-O-, the soft stuff of silicone life
def siloxane(size, seed=3, chains=9, melt=True):
    """Chains grown by bond lengths and angles with seeded turns, steered away from what is already there. Si-O 1.64, Si-C 1.87, O-Si-O 110, Si-O-Si 145 degrees (PRIOR)."""
    pts, els = [], []; hsize = np.array(size) / 2
    def place(a, b, c, r, th, ph): u = c - b; u /= np.linalg.norm(u); n = np.cross(b - a, u); n /= np.linalg.norm(n) + 1e-12; m = np.cross(n, u); return c + r * (-math.cos(th) * u + math.sin(th) * (math.cos(ph) * m + math.sin(ph) * n))
    grid = {}
    def key(p): return tuple(np.floor(p / 3.2).astype(int))
    def clash(p, own):
        k = key(p); w = 0.
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for l in (-1, 0, 1):
                    for q, c, t in grid.get((k[0] + i, k[1] + j, k[2] + l), ()):
                        if c == own[0] and abs(t - own[1]) < 3: continue
                        d = np.linalg.norm(p - q); w += max(0, 3.6 - d) ** 2
        return w
    n = 0
    for ch in range(chains):
        s = [seed, ch]; c0 = np.array([(u01(*s, i, 1) - .5) * 1.5 * size[i] for i in range(3)]); v = np.array([u01(*s, i, 2) - .5 for i in range(3)]); v /= np.linalg.norm(v); a = c0 - v * 3; b = c0 - v * 1.6 + np.array([.4, .1, 0]); c = c0; kind = 1
        for t in range(120):
            th = math.radians(110 if kind == 0 else 145); best = None
            for q in range(14):
                ph = 2 * math.pi * u01(*s, t, q, 3); p = place(a, b, c, 1.64, th, ph); w = clash(p, (ch, t)) + .02 * np.sum(np.maximum(np.abs(p) - hsize * 1.15, 0) ** 2) + .3 * u01(*s, t, q, 4)
                if best is None or w < best[0]: best = (w, p)
            p = best[1]; kind ^= 1; e = 'Si' if kind == 0 else 'O'; pts.append(p); els.append(IX[e]); grid.setdefault(key(p), []).append((p, ch, t)); a, b, c = b, c, p
            if e == 'O' and t > 1:
                # two methyls on the silicon before
                si, o1, o2 = b, a, c; x = (o1 - si) / np.linalg.norm(o1 - si); y = (o2 - si) / np.linalg.norm(o2 - si); m = -(x + y); m /= np.linalg.norm(m); w = np.cross(x, y); w /= np.linalg.norm(w)
                for sg in (-1, 1):
                    d = m * math.cos(math.radians(55)) + w * sg * math.sin(math.radians(55)); cc = si + d * 1.87; pts.append(cc); els.append(IX['C']); grid.setdefault(key(cc), []).append((cc, ch, t)); u = np.cross(d, m + w * .3); u /= np.linalg.norm(u); z = np.cross(d, u); ph = 6.28 * u01(*s, t, sg, 9)
                    for j in range(3): g = ph + j * 2.0944; pts.append(cc + d * .363 + 1.028 * (math.cos(g) * u + math.sin(g) * z)); els.append(IX['H'])
    P, E = np.array(pts), np.array(els); k = np.all(np.abs(P) < hsize, 1); return E[k], P[k]
