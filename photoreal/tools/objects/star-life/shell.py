"""Cell shells grown from a record. Unit length: the cell's radius (5 um when full grown). +x is the drive face.

Causes of the form: rolled carbon closes a ball with twelve five-sided corners, so it is slightly faceted (KNOWN for carbon onions); carbon grows by winding steps
round one flaw, so the newest leaf ends in a spiral stair (KNOWN for graphite); a shell laid down warm and cooled wrinkles in straight creases that meet (KNOWN for thin
graphite). The dish that sends the drive line is OURS. Record fields, ranges and what hangs together: records/README.md.
"""
import json, os
from trace import *
REC = json.load(open(os.path.join(HERE, 'records', 'shells.json')))
LO = {k: v[0] for k, v in REC['ranges'].items()}; HI = {k: v[1] for k, v in REC['ranges'].items()}
def record(name): return {**REC['base'], **REC['shells'][name]}
def relative(r, seed, step=.35):
    """Another cell of the same kind of life: every number slides inside its range."""
    g = np.random.default_rng([seed, 9]); o = {**r, 'seed': seed}
    for k in LO: o[k] = float(np.clip(r[k] + step * g.normal() * .4 * (HI[k] - LO[k]), LO[k], HI[k]))
    return o
def blend(a, b, t=.5): return {**a, **{k: (1 - t) * a[k] + t * b[k] for k in LO}}
def lend(a, b, *parts): return {**a, **{k: b[k] for q in parts for k in REC['parts'][q]}}
def rot(seed): q, r = np.linalg.qr(np.random.default_rng([seed, 3]).normal(size=(3, 3))); return q * np.sign(np.linalg.det(q))
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def relief(n, r):
    """Radius, wear and drive share for directions n. The outer face of a whole shell."""
    s = int(r['seed']); c, tri = ico(0); q = n @ rot(s); f = unit(c[tri].mean(1)); d = np.sort(q @ f.T, 1)[:, ::-1]; h = .7947 / d; soft = .035; k = np.clip(.5 + .5 * (h[:, 1] - h[:, 0]) / soft, 0, 1); poly = h[:, 1] + (h[:, 0] - h[:, 1]) * k - soft * k * (1 - k); poly = poly / .86
    R = 1 + r['facet'] * (poly - 1) + r['swell'] * .05 * fbm(n, 1.5, s + 1, 3)
    # the stair: height climbs slowly round the far pole and drops at the edge of each leaf
    rim = np.arccos(np.clip(n[:, 0], -1, 1)); th = np.pi - rim; az = np.arctan2(n[:, 2], n[:, 1]); turn = r['turns'] * th / np.pi + r['arms'] // 1 * az / (2 * np.pi) + r['ragged'] * (.30 * fbm(n, 1.5, s + 4, 2) + .05 * fbm(n, 4.5, s + 5, 3, .5)); u = turn - np.floor(turn); step = r['step'] * .01; fade = sm(.15, .5, th) * sm(.62, .82, rim)
    stair = step * (sm(0, .035, u) * (1 - 0 * u) - .55 * sm(.06, 1, u) + .55 * np.exp(-u / .06) * sm(0, .03, u))
    # creases: thin raised lines between far-spaced centres, broken here and there
    g = np.random.default_rng([s, 7]); m = int(r['creases']); pts = unit(g.normal(size=(max(m, 4), 3))); nn = unit(n + .10 * np.stack([fbm(n, 2., s + 11 + i, 2) for i in range(3)], 1)); a = np.sort(np.concatenate([np.sort(np.arccos(np.clip(b @ pts.T, -1, 1)), 1)[:, :3] for b in np.array_split(nn, 40)]), 1); e = (a[:, 1] - a[:, 0]) * .5
    crease = r['crease'] * .012 * np.exp(-(e / .012)**2) * sm(-.5, .5, fbm(n, 2.1, s + 15, 2)) * sm(.02, .08, a[:, 0]) if m else 0
    dish = r['face'] * .8; e0 = rim / dish; hollow = sm(1.02, .93, e0); lip = np.exp(-((e0 - 1.04) / .05)**2); ribs = np.sin(az * round(r['ribs'])) * sm(.25, .6, e0) * sm(.97, .85, e0); rings = np.cos(e0 * 24) * sm(.05, .2, e0) * sm(.97, .85, e0)
    R = R + (stair * fade + crease * fade) * (1 - hollow) + .028 * lip - hollow * (.035 + .05 * (1 - e0**2)) + .0022 * hollow * (ribs + .6 * rings); fine = .0010 * fbm(n, 22., s + 21, 3, .6) * (1 - hollow) * r['worn']
    wear = np.clip(.5 * fbm(n, 1.9, s + 30, 3) + .9 * (u - .4) * fade, -1.2, 1.2) * (1 - hollow); return R + fine, wear, hollow, u


def whole(r, level=7): v, t = ico(level); R, w, h, _ = relief(v, r); return v * R[:, None], t, np.stack([w, h, np.ones(len(v)), np.zeros(len(v))], 1)
def dividing(r, level=7, apart=.62):
    """Two balls still joined: the outline of a charged drop as it splits (an oval of Cassini), new leaves drawn over the waist."""
    v, t = ico(level); s = int(r['seed']); c = v[:, 0]; b = 1.0; a = apart * 1.52; c2 = 2 * c * c - 1; q = a * a * c2 + np.sqrt(np.maximum(b**4 - a**4 * (1 - c2 * c2), 1e-6)) if a < b else None; R = np.sqrt(q); p = v * R[:, None]; side = np.sign(c); f = a * np.stack([side, 0 * c, 0 * c], 1); n = unit(np.stack([p[:, 0] - f[:, 0] * sm(0, .35, np.abs(p[:, 0])), p[:, 1], p[:, 2]], 1)); out = n * side[:, None] * np.array([1, 0, 0]) + n * np.array([0, 1, 1])
    A, w, h, u = relief(n * np.array([1, 1, 1]), {**r, 'face': .01}); x = np.abs(p[:, 0]); az = np.arctan2(p[:, 2], p[:, 1]); band = sm(.62, .1, x); ring = np.stack([np.cos(az), np.sin(az), 0 * az], 1); hem = x - .42 - .07 * fbm(np.stack([np.cos(az), np.sin(az), side], 1), 1.6, s + 41, 3) ; lip = .035 * sm(.012, -.012, hem) * (1 + .7 * np.exp(hem / .05) * (hem < 0)); pull = .007 * np.sin(az * 23 + 1.2 * fbm(ring, 1.2, s + 44, 2)) * band * sm(0, .1, x + .05)
    p = p + n * ((A - 1) * (1 - band * .8) + lip + pull)[:, None]; return p * .80, t, np.stack([w * (1 - band) - .5 * band, 0 * w, np.ones(len(v)), .6 * band], 1)
def broken(r, level=7, leaves=5, wide=1.15, at=(.15, -1., .35)):
    """A shell burst open: leaves one inside another, each torn along its own line and curled back at the tear; pieces drift off."""
    s = int(r['seed']); v, t = ico(level); at = unit(np.array(at)); out = []; g = np.random.default_rng([s, 77]); e1 = unit(np.cross(at, [0, 0, 1.])); e2 = np.cross(at, e1)
    for l in range(leaves):
        R, w, h, u = relief(v, {**r, 'seed': s + 13 * l, 'step': r['step'] * .8}); a = np.arccos(np.clip(v @ at, -1, 1)); az = np.arctan2(v @ e2, v @ e1); ring = np.stack([np.cos(az), np.sin(az), np.full(len(az), l * .37)], 1); tear = wide * (1 - .10 * l) * (1 + .20 * fbm(ring, .9, s + 50, 2)) + .16 * np.abs(((az * 7 / 6.2832 + .35 * fbm(ring, 1.2, s + 51 + l, 2)) % 1) * 2 - 1) - .08 + .025 * fbm(v, 7., s + 55 + l, 3)
        d = a - tear; keep = d; lift = np.exp(-np.maximum(d, 0) / .20); flap = .5 + .5 * np.tanh(2.2 * fbm(ring, 1.1, s + 60 + l, 2)); out_dir = unit(v - at * (v @ at)[:, None]); R = R - .075 * l; curl = lift**1.5 * (.16 + .34 * flap); p = v * (R + .55 * curl)[:, None] + out_dir * (.62 * curl)[:, None]; near = d > -.06
        tt = t[near[t].all(1)]; out.append((p, tt, np.stack([w, h * (l == 0), keep * 10, np.full(len(v), .9)], 1)))
    n = sum(len(o[0]) for o in out); off = np.cumsum([0] + [len(o[0]) for o in out]); return np.concatenate([o[0] for o in out]), np.concatenate([o[1] + k for o, k in zip(out, off)]), np.concatenate([o[2] for o in out])
def flake(seed, level=6, size=.30):
    """A torn-off piece of leaf, centred on itself."""
    v, t = ico(level); s = 900 + seed; R, w, h, u = relief(v, {**REC['base'], 'seed': s}); c = np.array([-1., 0, 0]); a = np.arccos(np.clip(v @ c, -1, 1)); az = np.arctan2(v[:, 2], v[:, 1]); ring = np.stack([np.cos(az), np.sin(az), 0 * az], 1); d = size * (1 + .45 * fbm(ring, 1.1, s, 3)) + .03 * fbm(v, 9., s + 1, 3) - a; near = d > -.05; p = v * R[:, None]; p[:, 0] += 1; bend = np.random.default_rng(s).normal(0, 1.1); p[:, 0] += bend * p[:, 1]**2 + .5 * bend * p[:, 1] * p[:, 2]; return p, t[near[t].all(1)], np.stack([w, 0 * w, d * 10, np.full(len(v), 1.)], 1)
