"""A pulsar's nebula and an old nova's shell as webs of curves. Kernel: web.cpp. `python web.py OUT [names]`; W, SPP as in scenes2.py.

Threads. The light wind pushes on heavy gas, so the shell breaks into cells: the wind bulges out through each cell and the heavy gas drains to the walls between them,
then falls inward (toward the pulsar) as fingers, longest where walls meet. So: a net of cell walls drawn on the shell (three sizes, one inside the other), each wall a loose
rope of strands; from the walls hang fingers that gather their strands and end in a thicker head. Everything is one connected web in one frame, warped by one smooth field."""
from nebula import *
import nebula as NB
from scenes3 import show3, film3
from scipy.spatial import SphericalVoronoi
GN = 'fill torus ax ay az t shock skin major lump seed xray'.split()
class CGlow(ct.Structure): _fields_ = [(n, f32) for n in GN]
WL = build('web')


def glow_of(**k): G = CGlow(); [setattr(G, a, float(b)) for a, b in {**dict(fill=1., torus=16., ax=AXIS[0], ay=AXIS[1], az=AXIS[2], t=0., shock=.082, skin=1., major=1.42, lump=.050, seed=1, xray=0.), **k}.items()]; return G
def nz(p, f, seed, octv=3, gain=.55): a = arr(p); o = np.zeros(len(p), np.float32); WL.noise_at(len(p), a[1], f32(f), int(seed), octv, f32(gain), o.ctypes.data_as(fp)); return o
def outl(G, p): a = arr(p); o = np.zeros(len(p), np.float32); WL.outline_at(ct.byref(G), len(p), a[1], o.ctypes.data_as(fp)); return o
def nz3(p, f, seed, octv=3, gain=.55): return np.stack([nz(p + s, f, seed + 40 * i, octv, gain) for i, s in enumerate((0., 13.7, 41.3))], 1)


def cells(n, g, relax=1):
    """Corners and walls of n cells of uneven size on the unit sphere."""
    p = LK.unit(g.normal(size=(n, 3)))
    for _ in range(relax + 1):
        v = SphericalVoronoi(p); v.sort_vertices_of_regions(); c = np.array([LK.unit(v.vertices[r].mean(0)) for r in v.regions]); p = LK.unit(p + .8 * (c - p)) if _ < relax else p
    e = {tuple(sorted((r[i], r[i - 1]))) for r in v.regions for i in range(len(r))}; return v.vertices, np.array(sorted(e))


def ropes(A, B, dA, dB, wide, strands, step, g, seed, wander=.10):
    """Points along ropes from directions A to B at relative depths dA to dB (1 = on the outline). Returns direction, depth, place along, rope, strand."""
    L = np.arccos(np.clip((A * B).sum(1), -1, 1)); n = np.maximum((L / step).astype(int), 4); rid = np.repeat(np.arange(len(A)), n); s = np.concatenate([(np.arange(k) + .5) / k for k in n]); a, b, l = A[rid], B[rid], np.maximum(L[rid], 1e-4); d = (np.sin((1 - s) * l)[:, None] * a + np.sin(s * l)[:, None] * b) / np.sin(l)[:, None]
    q = dA[rid] * (1 - s) + dB[rid] * s; out = []
    side = LK.unit(np.cross(a, b) + 1e-9)
    for k in range(strands):
        env = np.sin(np.pi * s)**.5; key = d * 1. + rid[:, None] * np.array([7.13, 3.7, 1.9]) + k * 5.31; w = wide[rid] * env; o1 = nz(key, 4.5, seed + k, 3, .6) * w; o2 = nz(key + 9.1, 4.5, seed + 60 + k, 3, .6) * w; bow = np.sin(np.pi * s) * l * wander * nz(np.stack([rid * 1.37 + .5, rid * 0., rid * 0.], 1), 1., seed + 99, 1)
        out.append((LK.unit(d + side * (o1 + bow)[:, None]), q + .8 * o2, s, rid, np.full(len(s), k)))
    return [np.concatenate(v) for v in zip(*out)]


def even(x, w, *rest):
    """Re-space each strand by its true length (the warp stretches it): a point every 0.8 widths, light in proportion to length. Strands are runs of neighbours; a jump ends one."""
    d = np.linalg.norm(np.diff(x, axis=0), axis=1); near = d < 14 * w[:-1]; k = np.where(near, np.minimum(np.ceil(d / (.8 * w[:-1])), 16), 1).astype(int); i = np.repeat(np.arange(len(d)), k); u = np.concatenate([np.arange(a) for a in np.unique(k)]) if False else (np.arange(len(i)) - np.repeat(np.cumsum(k) - k, k)) / k[i]
    f = lambda a: a[i] * (1 - u.reshape(-1, *[1] * (a.ndim - 1))) + a[i + 1] * u.reshape(-1, *[1] * (a.ndim - 1)); ok = near[i]; len_ = (d / k)[i][ok] / w.mean(); X = f(x)[ok]; return (X, f(w)[ok], f(rest[0])[ok] * len_, *[f(r)[ok] * (len_ if j else 1) for j, r in enumerate(rest[1:])])


def crab(seed=1, density=1.):
    """All threads of the nebula. Returns points (x y z width r g b dust), light normalised to a total luminance of 1."""
    g = np.random.default_rng(seed); G = glow_of(seed=seed); P = []
    def place(d, q):      # one smooth warp for everything keeps joints joined
        w = nz3(d, 2.6, 801, 3) * .070 + nz3(d, 8.5, 821, 2) * .018; e = LK.unit(d + w); return e * (q * outl(G, e))[:, None]
    def add(x, width, light, io, dust): f = lambda a: np.broadcast_to(np.asarray(a, float), len(x)).copy(); P.append(even(x, f(width), f(light), f(io), f(dust)))
    nets = ((62, .020, 7, .0026, .0024, 1.00, 1.0, .075), (380, .010, 3, .0022, .0017, .55, .30, .035), (2600, .005, 2, .0020, .0012, .35, .075, .015))
    for i, (n, wide, strands, step, width, keep, bright, deep) in enumerate(nets):
        V, E = cells(n, g, 1 if i < 2 else 0); dep = .975 - deep * (.6 + 1.0 * g.random(len(V))) + .010 * i; m = nz(V[E].mean(1), 1.9, 831 + i, 3); E = E[(g.random(len(E)) < keep * (1 + .55 * m)) if keep < 1 else np.ones(len(E), bool)]; eb = np.exp(g.normal(0, .65, len(E))) * bright
        d, q, s, rid, k = ropes(V[E[:, 0]], V[E[:, 1]], dep[E[:, 0]], dep[E[:, 1]], wide * g.lognormal(0, .4, len(E)), strands, step / density**.5, g, 840 + 20 * i); x = place(d, q + (.5 - np.abs(s - .5)) * deep * .5)
        cl = np.exp(.42 * nz(x, 11, 851 + i, 5, .62) + .85 * nz(x, 2.1, 861, 2) - .5) * np.where(k == 0, 2.2, .35 + .45 * (k % 2)); add(x, width * np.exp(.30 * nz(x, 23, 871, 2)), eb[rid] * cl * width / .0024, nz(x, 1.7, 881, 3) + .5 * (i - 1), (i < 2) * .8 * (k < 3))
        if i == 2: continue
        # Fingers: at every corner of the large net, and along walls of both. They start as a spread of strands on the wall, gather, thin out and end in a head.
        nf = int((300, 420)[i]); at = g.integers(0, len(d), nf); root_d, root_q = d[at], q[at]
        if i == 0: root_d, root_q = np.concatenate([V, V, root_d]), np.concatenate([dep, dep, root_q])
        m_ = len(root_d); Lf = np.clip(g.lognormal(np.log((.125, .055)[i]), .55, m_), .02, .36); Lf[:len(V) * 2 * (i == 0)] *= 1.35; Lf = np.clip(Lf, .02, .38); lean = LK.unit(np.cross(root_d, g.normal(size=(m_, 3)))) * (g.normal(0, .065, m_) * 1.)[:, None]; fb = np.exp(g.normal(0, .55, m_)) * (1.0, .32)[i]
        for j in range((5, 3)[i]):
            nst = np.maximum((Lf / (step * .9)).astype(int), 6); fid = np.repeat(np.arange(m_), nst); u = np.concatenate([(np.arange(c) + .5) / c for c in nst]); spread = (.034, .016)[i] * (np.exp(-u * 4.5) * 1.3 + .10) * np.sqrt(Lf[fid] / .1); ang = 2.4 * j + 1.7 * fid + 2.2 * u; e1 = LK.unit(np.cross(root_d, [.31, .2, .93])); e2 = np.cross(root_d, e1)
            wig = nz3(np.stack([fid * 1.71, u * Lf[fid] * 9, np.full(len(u), j * .35)], 1), 1., 891, 3) * (.0065 * np.minimum(u * 3, 1) * np.sqrt(Lf[fid] / .1))[:, None]
            dd = LK.unit(root_d[fid] + e1[fid] * (np.cos(ang) * spread)[:, None] + e2[fid] * (np.sin(ang) * spread)[:, None] + lean[fid] * (u**1.4 * Lf[fid] / .15)[:, None] + wig); qq = root_q[fid] - Lf[fid] * u * (1 - .10 * (j > 1)) + .010 * nz(np.stack([fid * 1.3, u * 6, np.full(len(u), j * 1.)], 1), 1., 895, 2); x = place(dd, qq); head = np.exp(-((u - .93) / .065)**2)
            wd = width * (.95 - .30 * u + 1.25 * head) * np.exp(.25 * nz(x, 25, 896, 2)); add(x, wd, fb[fid] * np.exp(.42 * nz(x, 16, 897, 4, .6) - .1) * (.75 + .5 * u + 1.7 * head) * (1.5 if j == 0 else .6) * wd / .0024, nz(x, 1.7, 881, 3) - .75 * u, 1.1 * (j < 2) * (1 + 1.5 * head))
    x, w, l, io, du = (np.concatenate([np.broadcast_to(np.asarray(p[k], float), (len(p[0]),) + np.shape(p[k])[1:]) if np.ndim(p[k]) == 0 else p[k] for p in P]) for k in range(5))
    # Layers of ionisation: a thin cool core in red light (H-alpha, [N II], [S II]) inside a wider sheath of [O III]; outer and thinner threads are more ionised.
    hi = 1 / (1 + np.exp(-2.2 * (io + .05))); red = np.array([1., .105, .10]); core = l[:, None] * (1 - .62 * hi)[:, None] * red + l[:, None] * (.10 + .16 * hi)[:, None] * np.array([.05, .80, .60]); sheath = (l * (.10 + .40 * hi))[:, None] * np.array([.05, .80, .60]) + l[:, None] * .10 * red
    a = np.concatenate([x, w[:, None], core, (du * l**.5 * 1.)[:, None]], 1); pick = np.arange(0, len(x), 2); b = np.concatenate([x[pick] + nz3(x[pick], 30, 899, 1) * .0015, 2.6 * w[pick, None], 2 * sheath[pick], np.zeros((len(pick), 1))], 1); out = np.concatenate([a, b]).astype(np.float32)
    out[:, 4:7] /= (out[:, 4:7] @ D.LUM).sum(); out[:, 7] *= 1 / max(out[:, 7].sum(), 1e-9); return out


_w = {}
def crab_points(seed=1):
    if seed not in _w:
        f = os.path.join(HERE, '.cache', 'web_crab_%d_%d.npy' % (seed, int(os.path.getmtime(__file__))))
        if not os.path.exists(f): t = time.time(); os.makedirs(os.path.dirname(f), exist_ok=True); p = crab(seed); np.save('%s.%d.npy' % (f, os.getpid()), p); os.replace('%s.%d.npy' % (f, os.getpid()), f); print('web: %d points in %.1fs' % (len(p), time.time() - t), flush=True)
        _w[seed] = np.load(f)
    return _w[seed]


def split(p, cam, big=3.5, kids=6, rounds=2, wmax=1.):
    """Near the camera a strand is seen to be a braid of finer ones: replace wide points by `kids` thinner ones on smooth paths round the old one. Light and dust are kept."""
    for lv in range(rounds):
        v = p[:, :3] - cam.eye; z = v @ cam.f; near = (p[:, 3] < wmax) & (p[:, 3] / np.maximum(z, 1e-3) / cam.pix > big) & (z > .015) & (np.abs(v @ cam.r) < z * cam.pix * cam.w * .62 + 6 * p[:, 3]) & (np.abs(v @ cam.u) < z * cam.pix * cam.h * .62 + 6 * p[:, 3])
        if not near.any(): break
        q = p[near]; w = float(np.median(q[:, 3])); out = [p[~near]]
        for j in range(kids): c = q.copy(); c[:, :3] += nz3(q[:, :3] + 17.3 * j, .16 / w, 951 + j + 50 * lv, 3, .6) * (.95 * q[:, 3])[:, None]; b = np.exp(.7 * nz(q[:, :3] + 9.1 * j, .10 / w, 981 + j, 3) - .25) / kids; c[:, 3] *= .34; c[:, 4:] *= b[:, None]; out.append(c)
        p = np.concatenate(out)
    return p


def draw(cam, G, pts, slices=32, half=2, zmin=.02, rad=1.25):
    c = CCam((f32 * 3)(*cam.eye), (f32 * 3)(*cam.f), (f32 * 3)(*cam.r), (f32 * 3)(*cam.u), cam.pix, cam.w, cam.h, 1); im = np.zeros((cam.h, cam.w, 3), np.float32); n = np.zeros(2); p = arr(pts); WL.web(ct.byref(G), ct.byref(c), len(pts), p[1], slices, f32(rad), half, f32(zmin), im.ctypes.data_as(fp), n.ctypes.data_as(ct.c_void_p)); draw.steps = tuple(n); return im.astype(float)


LINES, DUST = .38, .55      # share of the nebula's visible light that comes in lines (PRIOR: about a third); mean dust depth of the threads' own columns
_u = {}
def glow_scale():
    """Luminance of the glow alone, summed over the sphere, in the same units as the threads' total."""
    if 'g' not in _u: c = Camera(VIEW * 8, fov=20., w=160, h=160); im = draw(c, glow_of(), np.zeros((1, 8), np.float32), 8, 1); _u['g'] = (im @ D.LUM).sum() * c.pix**2 * 64
    return _u['g']


def crab_light(c, lines=1., dust=1., **k):
    """cd/m2. Threads and glow together give the Crab's visible light: 1.3e36 erg/s, LINES of it in the threads."""
    k = {**dict(torus=2.4, skin=.22), **k}; p = crab_points().copy(); tot = L_NEB * 1e-7 * KCD / (4 * np.pi) / (R_NEB / 100)**2; gs = glow_scale(); p[:, 4:7] *= LINES / (1 - LINES) * gs * lines; p[:, 7] *= DUST * dust * 1.0; p = split(p, c); return draw(c, glow_of(**k), p) * tot * (1 - LINES) / gs


def at(e, target=(0, 0, 0), fov=45., up=(0, 0, 1)): return Camera(np.asarray(e, float), target, fov, S2.W_, S2.W_ * 9 // 16, up)
def _full(c, exposure, **k): im = crab_light(c, **k); return im + background(c, .35) + star_image(c, I_PSR, np.linalg.norm(c.eye) * R_NEB / 100), exposure
def crab_far(): c = at(VIEW * 4.2, fov=43.); im, w = _full(c, SB_NEB); return None, c, im, w, .6, 'A pulsar nebula, 950 years old, in a camera\'s colours (red: hydrogen and nitrogen, green: oxygen): a cage of threads thrown off by the star, fingers hanging inward, filled with the blue glow of the pulsar wind'
def crab_edge(): c = at(LK.unit(np.cross(VIEW, MJ_)) * 1.02 + MJ_ * .25, MJ_ * .62 - VIEW * .12, 68.); im, w = _full(c, SB_NEB); return None, c, im, w, .1, 'From just outside the edge: threads in front, the glow behind them, fingers hanging in from the rim, open sky beyond'
def crab_in(): c = at(-VIEW * .30 + LK.unit(np.cross(VIEW, MJ_)) * .42 + MJ_ * .10, -LK.unit(np.cross(VIEW, MJ_)) * .5 + MJ_ * .18, 84.); im, w = _full(c, SB_NEB); return None, c, im, w, -.7, 'From inside, 0.8 parsec from the pulsar: the ring and wisps ahead, the far wall of the cage beyond, fingers pointing at us'
def crab_xray():
    c = at(VIEW * .85, fov=50.); im = crab_light(c, lines=0., dust=0., skin=0., fill=.03, torus=16.); w = np.quantile(im @ D.LUM, .93); s = star_image(c, 1., 1.); return None, c, im + s / max(s.max(), 1e-30) * w * 300, w, .6, 'The same nebula in X-rays, 1.45 parsec from the pulsar: shock ring, wisps, torus and jets'
MJ_ = LK.unit(np.array([.29, -.55, .78]))


NOVA_AX = LK.unit(np.array([.52, .30, .80]))
def nova_points(seed=4, knots=2000):
    """An old nova's shell: a thin, slightly long ellipsoid made of clumps. A third of the clumps lie in a belt round its waist, a quarter in two polar caps, the rest in patches.
    Each clump is a ragged head with a tail blown outward by the faster wind that ran past it. Faint gas joins them in one thin skin."""
    g = np.random.default_rng(seed); A = NOVA_AX; e = LK.unit(np.cross(A, [.3, .2, 1.])); f = np.cross(A, e); red, teal = np.array([1., .11, .12]), np.array([.05, .80, .62]); P = []
    def on(mu, ph): d = np.sqrt(1 - mu**2)[:, None] * (np.cos(ph)[:, None] * e + np.sin(ph)[:, None] * f) + mu[:, None] * A; r = 1 / np.sqrt((1 - mu**2) / .80**2 + mu**2); return d, r
    def add(x, w, l, c, seg=None): P.append(np.concatenate([x, np.broadcast_to(np.asarray(w, float), len(x))[:, None], (np.broadcast_to(np.asarray(l, float), len(x))[:, None] * c), np.zeros((len(x), 1))], 1))
    n1, n2 = int(knots * .36), int(knots * .24); mu = np.concatenate([g.normal(0, .035, n1), np.sign(g.random(n2) - .5) * (1 - np.abs(g.normal(.055, .045, n2))), g.uniform(-.93, .93, 6 * knots)]).clip(-.999, .999); ph = g.uniform(0, 2 * np.pi, len(mu)); d, r = on(mu, ph); patch = nz(d, 2.0, 1001 + seed, 3); keep = np.where(np.arange(len(mu)) < n1 + n2, patch > -1.3, g.random(len(mu)) < .11 * np.exp(1.0 * patch)); d, r, mu, patch = d[keep], r[keep], mu[keep], patch[keep]; n = len(d)
    r = r * (1 + g.normal(0, .020, n) + .020 * nz(d, 3.1, 1011, 2)); sz = .0024 * g.lognormal(0, .50, n); b = g.lognormal(0, .9, n) * (sz / .0024)**1.6; belt = np.exp(-(mu / .12)**2); cap = 1 / (1 + np.exp(-(np.abs(mu) - .84) / .03)); hue = np.clip(.18 + .50 * cap - .10 * belt + .12 * g.normal(size=n), .05, .8)[:, None]; col = red * (1 - hue) + teal * hue
    m = 60; i = np.repeat(np.arange(n), m); z = g.normal(size=(len(i), 3)); bow = np.einsum('ij,ij->i', z, d[i]); z -= d[i] * bow[:, None]; k2 = (z * z).sum(1); off = (z * .75 + d[i] * (.45 * k2 + .22 * bow)[:, None]) * sz[i, None]      # a bow bent round the wind: the head's sides trail outward
    off *= np.exp(.35 * nz(np.stack([i * 1.7, k2, bow], 1), 1.3, 1017, 2))[:, None]; add(d[i] * r[i, None] + off, sz[i] * .26, b[i] / m * g.lognormal(0, .5, len(i)), col[i])
    T = np.clip(sz * g.lognormal(np.log(20), .6, n), .012, .22); side = LK.unit(np.cross(d, g.normal(size=(n, 3)))); u2 = np.cross(d, side)
    for j in range(4):
        c = np.maximum((T / (.55 * sz)).astype(int), 8); i = np.repeat(np.arange(n), c); u = np.concatenate([(np.arange(k) + .5) / k for k in c]); wob = nz3(np.stack([i * 1.7, u * T[i] * 28, np.full(len(u), 3.1 * j)], 1), 1., 1021, 2) * (sz[i] * (.35 + 1.5 * u))[:, None]; a = 2.1 * j + i; sp = (sz[i] * (.55 + .5 * u))[:, None] * (np.cos(a)[:, None] * side[i] + np.sin(a)[:, None] * u2[i])
        add((r[i] + u * T[i])[:, None] * d[i] + wob + sp, sz[i] * (.38 + .35 * u), 1.0 * b[i] / c[i] * np.exp(-2.2 * u) * np.exp(.5 * nz(d[i] * (r[i] + u * T[i])[:, None], 30, 1031, 2)), col[i] * .75 + teal * .25)
    # the skin that joins them: a faint net of walls and a dust of points on the same thin shell
    V, E = cells(1100, g, 0); dd, q, s, rid, k = ropes(V[E[:, 0]], V[E[:, 1]], np.ones(len(E)), np.ones(len(E)), np.full(len(E), .010), 3, .0018, g, 1040); w3 = LK.unit(dd + nz3(dd, 4., 1051, 3) * .05); mm = w3 @ A; rr = 1 / np.sqrt((1 - mm**2) / .80**2 + mm**2) * (1 + .020 * nz(w3, 3.1, 1011, 2)); lt = np.exp(1.2 * nz(w3, 2.0, 1001 + seed, 3) + .6 * nz(w3, 14, 1055, 3) - .6) * (1 + 1.6 * np.exp(-(mm / .10)**2)); h = np.clip(.45 + .2 * nz(w3, 2.5, 1061, 2), .1, .9)[:, None]; add(w3 * (rr * (q + .004 * (k - .5)))[:, None], .0019, .45 * b.sum() * lt / lt.sum(), red * (1 - h) + teal * h)
    nn = 500000; mu = g.uniform(-1, 1, nn); d, rr = on(mu, g.uniform(0, 2 * np.pi, nn)); lt = np.exp(1.3 * nz(d, 2.0, 1001 + seed, 3) + .8 * nz(d, 9, 1071, 4) - .9) * (1 + 1.8 * np.exp(-(mu / .10)**2)); add(d * (rr * (1 + .020 * nz(d, 3.1, 1011, 2) + g.normal(0, .010, nn)))[:, None], .0065, 1.0 * b.sum() * lt / lt.sum(), red * .5 + teal * .5)
    o = np.concatenate(P).astype(np.float32); o[:, 4:7] /= (o[:, 4:7] @ D.LUM).sum(); return o


_n = {}
def _nova(c, stops, note, bg=1.):
    if 'n' not in _n: _n['n'] = nova_points()
    q = split(_n['n'].copy(), c, wmax=.0062); im = draw(c, glow_of(fill=0., torus=0., skin=0.), q, slices=4, rad=1.4) * .020 + background(c, bg); return None, c, im + star_image(c, 6e-7, 1.), .012, stops, note
def nova_shell(): return _nova(at(LK.unit(np.array([-.8, -1., .30])) * 4.6, fov=49.), .9, 'Shell of a nova a hundred years after the blast: a thin skin of clumps, a belt round the waist, two caps, tails blown outward')
def nova_shell_near(): return _nova(at(LK.unit(np.array([-.8, -1., .25])) * 1.55 + np.array([.25, -.2, 0]), (.1, -.1, .15), fov=52.), -.4, 'The near side of the same shell: ragged heads with tails pointing away from the star')


WEB = 'crab_far crab_edge crab_in crab_xray nova_shell nova_shell_near'.split()
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n in sys.argv[2:] or WEB:
        t0 = time.time(); s, c, im, w, stops, note = globals()[n](); D.save('%s/%s.png' % (o, n), show3(im, w, stops, None, c), note if S2.W_ > 1500 else None)
        if S2.W_ > 1500: np.savez_compressed('%s/%s.npz' % (o, n), rgb=(im / w).clip(0, 6e4).astype(np.float16))
        print(n, '%.1fs' % (time.time() - t0), 'glow steps a pixel %.0f, points drawn %.2g' % draw.steps, 'med/white %.2g max %.2g' % (np.median(im) / w, im.max() / w), flush=True)
