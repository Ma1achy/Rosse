"""The predator, from a record: soft arms run together into one body, a cup that closes on prey, bubbles in which shells dissolve, grains of metal.
Shape: a field of rounded cones joined smoothly, turned to triangles by surface nets. Prey: list of (place, radius) it holds or reaches for; the flesh leaves a gap round each.
"""
import json
from shell import *
HUNT = json.load(open(os.path.join(HERE, 'records', 'hunters.json')))


def nets(f, lo, step):
    """Triangles of f = 0 on a regular grid (surface nets: one point in each mixed box, one quad through each crossed edge)."""
    s = f < 0; n = np.array(f.shape) - 1; c = [np.s_[i:i + n[0], j:j + n[1], k:k + n[2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]; S = sum(s[q].astype(np.int8) for q in c); mix = (S > 0) & (S < 8); idx = -np.ones(mix.shape, np.int64); at = np.argwhere(mix); idx[mix] = np.arange(len(at))
    v = np.stack([f[tuple(at.T + np.array([[i], [j], [k]]))] for i in (0, 1) for j in (0, 1) for k in (0, 1)], 1); cor = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float); P = np.zeros((len(at), 3)); W = np.zeros(len(at))
    for a in range(8):
        for b in range(a + 1, 8):
            if np.abs(cor[a] - cor[b]).sum() != 1: continue
            x = (v[:, a] < 0) != (v[:, b] < 0); t = v[x, a] / (v[x, a] - v[x, b]); P[x] += cor[a] + (cor[b] - cor[a]) * t[:, None]; W[x] += 1
    P = (at + P / W[:, None]) * step + lo; T = []
    for ax in range(3):
        o = [np.eye(3, dtype=int)[(ax + 1) % 3], np.eye(3, dtype=int)[(ax + 2) % 3]]; A = np.moveaxis(s, ax, 0); e = np.argwhere(np.moveaxis(A[:-1] != A[1:], 0, ax)); e = e[(e[:, (ax + 1) % 3] > 0) & (e[:, (ax + 2) % 3] > 0) & (e[:, (ax + 1) % 3] < n[(ax + 1) % 3]) & (e[:, (ax + 2) % 3] < n[(ax + 2) % 3])]
        q = [idx[tuple((e - a * o[0] - b * o[1]).T)] for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; q = np.stack(q, 1); flip = s[tuple(e.T)]; q[~flip] = q[~flip][:, ::-1]; T += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    return P, np.concatenate(T)


def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def body(r, prey=(), cup=(), seedling=0, n=150):
    """prey: (place, radius) wholly inside; cup: (place, radius, close 0..1) being wrapped. Returns mesh, and the arms' curves."""
    g = np.random.default_rng([int(r['seed']), seedling]); S = r['size']; m = int(round(r['arms'])); goal = [unit(np.array(c[0], float)) * 1. for c in cup]; dirs = goal + [d for d in unit(g.normal(size=(60, 3)) * [1, 1, .75])]; keep = []
    for d in dirs:
        if len(keep) < m and all(d @ k < .72 for k in keep): keep.append(d)
    curves = []
    for i, d in enumerate(keep):
        L = S * (.55 + r['reach'] * g.uniform(.55, 1.15)); u = np.linspace(0, 1, 14)[:, None]; a, b = unit(np.cross(d, [.3, .2, 1])), None; b = np.cross(d, a)
        if i < len(cup): L = np.linalg.norm(cup[i][0]) - cup[i][1] * .6; w = .3
        else: w = 1.
        p = d * L * u + r['wander'] * w * L * .35 * (a * np.sin(u * g.uniform(2, 5) + 0) * g.normal() + b * np.sin(u * g.uniform(2, 5)) * g.normal()) * np.sin(np.pi * u * (.5 if w == 1 else 1)); R = S * r['stout'] * (1.15 - .75 * u[:, 0]**.7) * (1 + .22 * np.sin(u[:, 0] * g.uniform(7, 12) + g.uniform(0, 6))) * (1 if w == 1 else 1.1); curves.append((p, R))
    lo = np.full(3, -S * (1.1 + r['reach'] * 1.15)) - .8; hi = -lo
    for c in list(cup) + list(prey): lo = np.minimum(lo, np.array(c[0]) - c[1] - 1.2); hi = np.maximum(hi, np.array(c[0]) + c[1] + 1.2)
    step = (hi - lo).max() / n; dim = np.ceil((hi - lo) / step).astype(int) + 1; X = np.stack(np.meshgrid(*[lo[i] + step * np.arange(dim[i]) for i in range(3)], indexing='ij'), -1).astype(np.float32); f = np.linalg.norm(X * [1, 1, 1.18], axis=-1) - S * .50; K = r['web'] * S * .30
    for p, R in curves:
        a = np.full(f.shape, 9e9, np.float32)
        for i in range(len(p) - 1): e = p[i + 1] - p[i]; q = X - p[i]; t = np.clip(q @ e / (e @ e), 0, 1); a = np.minimum(a, np.linalg.norm(q - t[..., None] * e, axis=-1) - (R[i] + (R[i + 1] - R[i]) * t)) if False else smin(a, (np.linalg.norm(q - t[..., None] * e, axis=-1) - (R[i] + (R[i + 1] - R[i]) * t)).astype(np.float32), .12)
        f = smin(f, a, K)
    flat = X.reshape(-1, 3)
    for c, R in prey: f = smin(f, np.linalg.norm(X - np.array(c), axis=-1) - R * 1.32, .5 * K)
    for c, R, close in cup:                                                            # a lip that runs round the prey, thin at its edge
        q = X - np.array(c); l = np.linalg.norm(q, axis=-1); ax = -unit(np.array(c, float)); ca = np.clip(q @ ax / np.maximum(l, 1e-6), -1, 1); ang = np.arccos(ca) / np.pi; az = fbm(unit(q.reshape(-1, 3)), 1.7, int(r['seed']) + 5, 3).reshape(l.shape); edge = close + .07 * az; th = R * (.10 + .30 * np.clip(1 - ang / np.maximum(edge, .05), 0, 1)**.8); lip = np.maximum(np.abs(l - R * 1.10 - th * .9) - th, (ang - edge) * np.pi * l * .8); f = smin(f, lip.astype(np.float32), .28 * R); f = np.maximum(f, -(l - R * 1.075))
    s = int(r['seed']) + 20; f = f + r['crumple'] * S * (.55 * fbm(flat, 1.5 / S, s, 2) + (.02 + .23 * min(1, r['crumple'] * 7)**3) * fbm(flat, 2.2, s + 3, 2)).reshape(f.shape)
    for a in range(3): f = .25 * np.roll(f, 1, a) + .5 * f + .25 * np.roll(f, -1, a)
    return nets(f, lo, step), curves


def place_hunter(C, r, at, turn, prey=(), cup=(), sick=0., n=150, seedling=0, shellkinds=None, leaf=None):
    """Adds one hunter with all that is in it to the list of copies. sick: 0 well .. 1 killed by nitrogen (it loses water: smaller, cloudy, wrinkled, bubbles gone)."""
    g = np.random.default_rng([int(r['seed']), 5, seedling]); q = {**r, 'crumple': r['crumple'] + .13 * sick, 'reach': r['reach'] * (1 - .75 * sick), 'size': r['size'] * (1 - .22 * sick), 'stout': r['stout'] * (1 + .2 * sick)}; (P, T), cur = body(q, prey, cup, seedling, n); me = r['metal']
    ab = np.array([.012, .030, .075]) * (.5 + 1.6 * me) * (1 + 1.5 * sick); fl = mat(FLESH, ior=1.05, sig=r['cloud'] * (1 + 14 * sick), g=.88 - .25 * sick, alb=(.995, .985 - .02 * sick, .95 - .08 * sick), abs=ab); k = mesh(P, T); C.append(put(at, 1, turn, k, fl)); M = np.asarray(turn); W = lambda p: np.asarray(at) + np.asarray(p) @ M
    v, t = ico(4); gr = mesh(v * (1 + .10 * fbm(v, 1.5, 3, 2))[:, None], t); dark = mat(SKIN, R0=.08, rough=.35, alb=(.20, .085, .035)); pale = mat(SKIN, R0=.04, rough=.5, alb=(.78, .70, .52), through=.6); nuc = mat(DROP, ior=1.03, sig=1.1, g=.8, alb=(.99, .97, .92), abs=(.05, .07, .10)); vac = mat(DROP, ior=.965, abs=(.02, .03, .06))
    C.append(put(W((-.10 * q['size'], .06 * q['size'], .05)), .24 * q['size'], None, gr, nuc))
    for i in range(int(r['grains'])):
        p, R = cur[int(g.integers(len(cur)))]; j = int(min(12, g.random()**1.3 * 13)); c = p[j] + unit(g.normal(size=3)) * R[j] * .72 * g.random()**.5
        if any(np.linalg.norm(c - np.array(x[0])) < x[1] * 1.45 for x in list(prey) + list(cup)): continue
        C.append(put(W(c), float(np.exp(g.normal(-2.5, .35))), rot(i), gr, dark if g.random() < me else pale))
    if sick < .5:
        for i in range(9): p, R = cur[i % len(cur)]; j = int(g.integers(2, 9)); C.append(put(W(p[j] + g.normal(size=3) * R[j] * .15), R[j] * g.uniform(.25, .5), None, gr, vac))
    if shellkinds: 
        for (c, R), (kk, mm) in zip(list(prey), shellkinds): C.append(put(W(c), R * 1.17, None, gr, vac)); C.append(put(W(c), R * .98, rot(int(kk) + 3), kk, mm))
