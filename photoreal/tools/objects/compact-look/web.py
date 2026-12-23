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


def split(p, cam, big=2.6, kids=6, rounds=3, wmax=1., lens=(.025, .10)):
    """Near the camera a strand is seen to be a braid of finer ones: replace wide points by `kids` thinner ones on smooth paths round the old one. Light and dust are kept."""
    if lens[0] > .03: z = (p[:, :3] - cam.eye) @ cam.f; p = p[(z > lens[0]) | (z < 0)]      # nothing is made of gas that will not be drawn
    for lv in range(rounds):
        limit = 1.75 * (.0024, .0008, .00027)[lv]; v = p[:, :3] - cam.eye; z = v @ cam.f; near = (p[:, 3] < wmax) & (p[:, 3] / np.maximum(z, 1e-3) / cam.pix > big) & (z > .015) & (np.abs(v @ cam.r) < z * cam.pix * cam.w * .62 + 6 * p[:, 3]) & (np.abs(v @ cam.u) < z * cam.pix * cam.h * .62 + 6 * p[:, 3])
        if not near.any(): break
        q = p[near]; w = (.0024, .0008, .00027)[lv]; u = np.clip(q[:, 3] / np.maximum(z[near], 1e-3) / cam.pix / big - 1, 0, 1); f = u * u * (3 - 2 * u); old = q.copy(); old[:, 4:] *= (1 - f)[:, None]; out = [p[~near], old[f < .999]]      # the coarse strand fades out while the fine ones fade in, over a factor two in distance: no pop
        soft = q[:, 3] > limit      # sheaths and heads: wide soft points that only need to be broken up a little; strewn as far as threads they would turn into dots
        if soft.any():
            c0 = q[soft]; fs = f[soft]
            for j in range(4): c = c0.copy(); c[:, :3] += nz3(c0[:, :3] + 23.1 * j, .045 / w, 931 + j + 50 * lv, 3, .55) * (.55 * c0[:, 3])[:, None]; c[:, 3] *= (.50, .62, .75, .95)[j]; c[:, 4:] *= (np.exp(.75 * nz(c0[:, :3] + 7.7 * j, .09 / w, 941 + j, 3, .6) - .2) * fs / 4)[:, None]; out.append(c)
        ix = np.nonzero(near)[0][~soft]; q, f = q[~soft], f[~soft]
        if not len(q): p = np.concatenate(out); continue
        nx = np.minimum(np.arange(len(q)) + 1, len(q) - 1); joined = (ix[nx] == ix + 1) & (np.linalg.norm(q[nx, :3] - q[:, :3], axis=1) < 2.5 * q[:, 3])      # the next point on the same strand
        fine_q = []
        for m in (5, 2):      # thin threads need points closer together than their parent's, or they turn into beads
            e = np.concatenate([np.where(joined[:, None], q + (q[nx] - q) * (k / m), q) for k in range(m)]); e[:, 4:] /= m; fine_q.append((e, np.tile(f, m)))
        for j in range(kids):      # threads leave and rejoin the braid (slow large wander), break into gaps, differ in width and light: gas, not wire
            q, f = fine_q[int(j % 6 > 3)]; c = q.copy(); fray = .85 + 1.1 * np.maximum(nz(q[:, :3] + 3.3 * j, .04 / w, 991 + j, 2), 0); c[:, :3] += nz3(q[:, :3] + 17.3 * j, .10 / w, 951 + j + 50 * lv, 3, .55) * (fray * q[:, 3])[:, None]; b = np.exp(1.25 * nz(q[:, :3] + 9.1 * j, .13 / w, 981 + j, 4, .66) - .62) * (1.9, 1.3, 1., .8, .6, .4)[j % 6] / kids; c[:, 3] *= (.24, .30, .34, .42, .60, .95)[j % 6]; c[:, 4:] *= (b * f)[:, None]; out.append(c)
        p = np.concatenate(out)
    z = (p[:, :3] - cam.eye) @ cam.f; k = np.clip((z - lens[0]) / (lens[1] - lens[0]), 0, 1); close = (z > 0) & (k < 1); p[close, 4:] *= (k * k * (3 - 2 * k))[close, None]      # gas that would touch the lens fades out before it gets there
    return p


def merged(p, k):
    """Every k neighbours on a strand become one point at their centre of light, wide enough to cover them. Light and dust are kept exactly. Neighbours that are not on one strand stay apart."""
    if k == 1: return p
    d = np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1); run = np.concatenate([[0], np.cumsum(d > 3 * p[1:, 3] + 1e-4)]); at = np.arange(len(p)); first = np.concatenate([[0], np.nonzero(np.diff(run))[0] + 1]); g = run * 0 + (at - first[run]) // k; key = np.concatenate([[0], np.cumsum((np.diff(run) != 0) | (np.diff(g) != 0))]); n = key[-1] + 1
    S = lambda v: np.bincount(key, v, n); l = p[:, 4:7] @ D.LUM + 1e-3 * p[:, 7] / max(p[:, 7].max(), 1e-30) * 1e-9 + 1e-20; L = S(l); x = np.stack([S(l * p[:, i]) / L for i in range(3)], 1); r2 = ((p[:, :3] - x[key])**2).sum(1); w = np.sqrt(S(l * (p[:, 3]**2 + r2 * .5)) / L); return np.concatenate([x, w[:, None]] + [S(p[:, i])[:, None] for i in range(4, 8)], 1).astype(np.float32)


_m = {}
def level(p, name, dist, pix, target=1.1):
    """Points for a view from `dist`: the two merged levels whose spacing is nearest `target` pixels, faded into each other, so nothing jumps as the camera moves."""
    u = np.clip(np.log2(max(target * pix * dist / .0016, 1.)), 0, 4.999); a = int(u); f = u - a; f = f * f * (3 - 2 * f)
    for i in (a, a + 1):
        if (name, i) not in _m: _m[name, i] = merged(p, 2**i)
    if f < .02: return _m[name, a]
    q, r = _m[name, a].copy(), _m[name, a + 1].copy(); q[:, 4:] *= 1 - f; r[:, 4:] *= f; return np.concatenate([q, r])


def draw(cam, G, pts, slices=32, half=2, zmin=.02, rad=1.25):
    c = CCam((f32 * 3)(*cam.eye), (f32 * 3)(*cam.f), (f32 * 3)(*cam.r), (f32 * 3)(*cam.u), cam.pix, cam.w, cam.h, 1); im = np.zeros((cam.h, cam.w, 3), np.float32); n = np.zeros(2); p = arr(pts); WL.web(ct.byref(G), ct.byref(c), len(pts), p[1], slices, f32(rad), half, f32(zmin), im.ctypes.data_as(fp), n.ctypes.data_as(ct.c_void_p)); draw.steps = tuple(n); return im.astype(float)


LINES, DUST = .38, .55      # share of the nebula's visible light that comes in lines (PRIOR: about a third); mean dust depth of the threads' own columns
_u = {}
def glow_scale():
    """Luminance of the glow alone, summed over the sphere, in the same units as the threads' total."""
    if 'g' not in _u: c = Camera(VIEW * 8, fov=20., w=160, h=160); im = draw(c, glow_of(), np.zeros((1, 8), np.float32), 8, 1); _u['g'] = (im @ D.LUM).sum() * c.pix**2 * 64
    return _u['g']


def crab_light(c, lines=1., dust=1., lens=(.025, .10), **k):
    """cd/m2. Threads and glow together give the Crab's visible light: 1.3e36 erg/s, LINES of it in the threads."""
    k = {**dict(torus=2.4, skin=.22), **k}; p = crab_points().copy(); tot = L_NEB * 1e-7 * KCD / (4 * np.pi) / (R_NEB / 100)**2; gs = glow_scale(); p[:, 4:7] *= LINES / (1 - LINES) * gs * lines; p[:, 7] *= DUST * dust * 1.0; p = split(p, c, lens=lens); return draw(c, glow_of(**k), p) * tot * (1 - LINES) / gs


def at(e, target=(0, 0, 0), fov=45., up=(0, 0, 1)): return Camera(np.asarray(e, float), target, fov, S2.W_, S2.W_ * 9 // 16, up)
def _full(c, exposure, **k): im = crab_light(c, **k); return im + background(c, .35) + star_image(c, I_PSR, np.linalg.norm(c.eye) * R_NEB / 100), exposure
def crab_far(): c = at(VIEW * 4.2, fov=43.); im, w = _full(c, SB_NEB); return None, c, im, w, .6, 'A pulsar nebula, 950 years old, in a camera\'s colours (red: hydrogen and nitrogen, green: oxygen): a cage of threads thrown off by the star, fingers hanging inward, filled with the blue glow of the pulsar wind'
def crab_edge(): c = at(LK.unit(np.cross(VIEW, MJ_)) * 1.02 + MJ_ * .25, MJ_ * .62 - VIEW * .12, 68.); im, w = _full(c, SB_NEB); return None, c, im, w, .1, 'From just outside the edge: threads in front, the glow behind them, fingers hanging in from the rim, open sky beyond'
def crab_in(): c = at(-VIEW * .30 + LK.unit(np.cross(VIEW, MJ_)) * .42 + MJ_ * .10, -LK.unit(np.cross(VIEW, MJ_)) * .5 + MJ_ * .18, 84.); im, w = _full(c, SB_NEB); return None, c, im, w, -.7, 'From inside, 0.9 parsec from the pulsar: the wind\'s glow all round, fingers reaching in from the wall of the cage'
def crab_xray():
    c = at(VIEW * .85, fov=50.); im = crab_light(c, lines=0., dust=0., skin=0., fill=.03, torus=16.); w = np.quantile(im @ D.LUM, .93); s = star_image(c, 1., 1.); return None, c, im + s / max(s.max(), 1e-30) * w * 300, w, .6, 'The same nebula in X-rays, 1.45 parsec from the pulsar: shock ring, wisps, torus and jets'
MJ_ = LK.unit(np.array([.29, -.55, .78]))


NOVA_AX = LK.unit(np.array([.52, .30, .80]))
def nova_points(seed=4, density=1.):
    """An old nova's shell: a slightly long, very thin ellipsoid with a braided belt round its waist, two fainter rings at 35 degrees, a tangle on each pole and torn patches between.
    Most of its light is in threads and folded sheets; knots are gathered on the threads, many faint and few bright (numbers fall as 1 / light, so each decade of brightness gives the same light)
    and wide in size. Tails belong to some knots only, from none to a tenth of the radius, bent by the wind they stand in."""
    g = np.random.default_rng(seed); A = NOVA_AX; red, teal = np.array([1., .11, .12]), np.array([.05, .80, .62]); P = []
    def radius(d): m = d @ A; return 1 / np.sqrt((1 - m**2) / .80**2 + m**2) * (1 - .050 * np.exp(-(m / .16)**2)) * (1 + .020 * nz(d, 1.7, 1005, 2) + .014 * nz(d, 4.3, 1011, 3))      # pinched a little at the belt; dented
    def mask(d):      # where the gas is: belt, two tropic rings, caps, and patches that leave real holes
        m = d @ A + .016 * nz(d, 2.7, 1013, 2); p = nz(d, 1.55, 1001 + seed, 3); belt = np.exp(-(m / .048)**2) * (.85 + .35 * nz(d, 3.3, 1015, 2)).clip(.35); trop = sum(np.exp(-((m - s * .56) / .045)**2) for s in (-1, 1)) * (.35 + .7 * nz(d, 2.4, 1016, 2)).clip(0); cap = 1 / (1 + np.exp(-(np.abs(m) - .865) / .022)) * (.75 + .5 * nz(d, 4.1, 1017, 2)).clip(.1)
        return 4.8 * belt + .9 * trop + 1.15 * cap + .42 * np.exp(1.15 * p - .35), belt, cap
    def hue(d, belt, cap): return np.clip(.20 + .42 * cap - .10 * belt + .16 * nz(d, 2.2, 1019, 3), .05, .75)[:, None]
    def warp(d): return LK.unit(d + nz3(d, 2.3, 1021, 3) * .10 + nz3(d, 8., 1023, 3) * .026)
    def add(x, w, l, h): x = np.asarray(x); f = lambda a: np.broadcast_to(np.asarray(a, float), len(x))[:, None]; P.append(np.concatenate([x, f(w), f(l) * (red * (1 - h) + teal * h), np.zeros((len(x), 1))], 1))
    seeds = []
    for i, (n, wide, strands, step, width, keep, bright) in enumerate(((150, .030, 6, .0020, .0017, .75, 1.), (1100, .013, 3, .0018, .0013, .60, .42), (6500, .005, 1, .0016, .0010, .45, .17))):      # threads: torn nets of three sizes in one warp
        V, E = cells(n, g, 0); E = E[g.random(len(E)) < keep]; dep = 1 + g.normal(0, .012, len(V)); d, q, s, rid, k = ropes(V[E[:, 0]], V[E[:, 1]], dep[E[:, 0]], dep[E[:, 1]], wide * g.lognormal(0, .5, len(E)), strands, step / density, g, 1040 + 30 * i, wander=.35); e = warp(d); M, belt, cap = mask(e); r = radius(e) * (q + .4 * (q - 1) + .006 * nz(e, 21, 1061 + i, 2))
        l = bright * M * np.exp(g.normal(0, .8, len(E)))[rid] * np.exp(.95 * nz(e, 13, 1071 + i, 5, .66) - .5) * np.where(k == 0, 1.6, .7); ok = l > .03 * np.median(l); x = e * r[:, None]; xx, ww, ll, hh = even(x[ok], width * np.exp(.35 * nz(e[ok], 30, 1075, 2)), l[ok], hue(e, belt, cap)[ok, 0]); add(xx, ww, ll, (hh / np.maximum(ll * 0 + 1, 1e-9))[:, None]); seeds.append((e[ok], r[ok], l[ok]))
    total = lambda: sum(p[:, 4:7].sum() for p in P); threads = total()
    nn = int(700000 * density); d = LK.unit(g.normal(size=(nn, 3))); e = LK.unit(d + nz3(d, 3.1, 1081, 2) * .03); M, belt, cap = mask(e); fold = np.exp(-(np.abs(nz(e + nz3(e, 2.6, 1083, 3) * .12, 5.2, 1085, 5, .62)) / .16)); l = M * (.10 + fold) * np.exp(.7 * nz(e, 17, 1087, 4) - .3); add(e * (radius(e) * (1 + .010 * nz(e, 9, 1089, 3) + .0035 * g.normal(size=nn)))[:, None], .0030 + .0035 * g.random(nn), .55 * threads * l / l.sum() / 1.25, hue(e, belt, cap) * .8 + .15)      # sheets: a skin folded into bright creases
    # Knots.
    e, r, w = (np.concatenate(v) for v in zip(*seeds)); n = int(5200 * density**.5); at = g.choice(len(e), n, p=w / w.sum()); d, r = e[at], r[at] * (1 + g.normal(0, .010, n)); b = np.minimum((1 - g.random(n))**(-1 / 1.0), 500.); sz = .00080 * b**.30 * g.lognormal(0, .35, n); _, belt, cap = mask(d); h = np.clip(hue(d, belt, cap)[:, 0] + .10 * g.normal(size=n), .03, .85)
    side = LK.unit(np.cross(d, g.normal(size=(n, 3)))); s2 = np.cross(d, side); lump = np.clip((9 * b**.42).astype(int), 9, 130); i = np.repeat(np.arange(n), lump); z = np.clip(g.normal(size=(len(i), 3)) * g.lognormal(0, .35, (len(i), 1)), -2.6, 2.6); sx = g.lognormal(0, .45, (n, 2)); ha, hb, hd = z[:, 0] * sx[i, 0], z[:, 1] * sx[i, 1], z[:, 2]; k2 = np.minimum(ha**2 + hb**2, 5.)
    x = d[i] * r[i, None] + (side[i] * ha[:, None] + s2[i] * hb[:, None] + d[i] * (.55 * hd + .35 * k2)[:, None]) * sz[i, None]; x += nz3(x, 160, 1091, 2) * (.7 * sz[i])[:, None]; L = b[i] / lump[i] * g.lognormal(0, .7, len(i)); K = 1.05 * threads / 1.25 / b.sum(); add(x, sz[i] * g.uniform(.22, .6, len(i)), K * L, h[i, None])      # ragged heads, each stretched its own way
    tail = np.where(g.random(n) < .38, 0, sz * g.lognormal(np.log(14), .75, n)).clip(0, .16); T = np.nonzero(tail > .004)[0]
    for j in range(3):
        c = np.maximum((tail[T] / (.6 * sz[T])).astype(int), 6); i = np.repeat(T, c); u = np.concatenate([(np.arange(k) + .5) / k for k in c]); bend = nz3(np.stack([i * 1.7, u * tail[i] * 22, np.full(len(u), .4 * j)], 1), 1., 1095, 2) * (tail[i] * .16 * u)[:, None]; a = 2.1 * j + i; sp = (sz[i] * (.6 * (1 - .5 * u)))[:, None] * (np.cos(a)[:, None] * side[i] + np.sin(a)[:, None] * s2[i])
        add((r[i] + u * tail[i])[:, None] * d[i] + bend + sp, sz[i] * (.35 + .35 * u), 1.0 * K * b[i]**.85 / c[np.searchsorted(T, i)] * np.exp(-2.4 * u) * np.exp(.6 * nz(np.stack([i * 1.3, u * 5, u * 0 + j], 1), 1., 1097, 2)), np.clip(h[i, None] + .22 * u[:, None], 0, .9))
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
