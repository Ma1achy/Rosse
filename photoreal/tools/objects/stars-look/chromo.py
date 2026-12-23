"""Cool gas as threads: prominences and filaments (hanging sheets), fibrils and mottles anchored in the network. Lengths in Mm inside, radii outside.

Channels are those of `threads.over`: optical depth of H-alpha, and depth times source, in units of the disc-centre continuum.
Widths, speeds and sizes: threads 430-660 km; plumes 2-6 Mm wide, rising about 15 Mm at 13-17 km/s from dark bubbles; streams falling at 10 km/s
(Hinode, search extracts 1602.03821, 0801.1958, 0911.5091)."""
import numpy as np
from look import *
import threads as TH


def field2(g, sx, sz, k=22):
    """A smooth random function of (x, z) with unit variance and the given correlation lengths."""
    a = g.normal(size=k) / sx; b = g.normal(size=k) / sz; p = g.random(k) * 2 * np.pi
    return lambda x, z: np.sqrt(2 / k) * sum(np.cos(a[i] * x + b[i] * z + p[i]) for i in range(k))


def prominence(L, mid, along, length=150., height=42., thick=2.6, n=11000, m=72, seed=0, depth=1., lean=0., nfeet=5):
    """A quiescent prominence. Gas lies in dips of a nearly horizontal field; dips stack up, so the sheet looks like thin threads that hang and drain.
    Feet stand between bubbles that push up from below; the threads bend round a bubble and crowd into its bright rim; plumes rise out of it."""
    g = np.random.default_rng([L.star.seed, 91, seed]); mm = L.c.mm; t = L.c.t * 3.6                                         # Mm per (km/s)
    mid = unit(np.asarray(mid, float)); ax = unit(along - mid * (along @ mid)); sd = np.cross(mid, ax); hl = length / 2
    feet = np.sort(np.linspace(-.86, .86, nfeet) * hl + g.normal(0, .045 * length, nfeet)); fw = g.uniform(2.2, 5.5, nfeet); gap = np.diff(feet); bx = (feet[1:] + feet[:-1]) / 2 + g.normal(0, .06, len(gap)) * gap; br = np.clip(gap * g.uniform(.20, .46, len(gap)), 3, 15) * np.where(g.random(len(gap)) < .55, 1, .35); bz = g.uniform(.95, 1.7, len(gap)); bt = g.normal(0, .35, len(gap)); lump = field2(g, 4.5, 4.5)
    top1, top2, top3 = field2(g, 20, 1e9), field2(g, 6.5, 1e9), field2(g, 2.2, 1e9); crest = lambda x: height * np.clip(.56 + .23 * top1(x, 0) + .09 * top2(x, 0) + .035 * top3(x, 0), .14, 1.12) * np.sqrt(np.clip(1 - (np.abs(x) / hl)**3.5, .0, 1))
    slow, mids, tiny, patch, patch2, occ = field2(g, 24, 34), field2(g, 9, 17), field2(g, 3.2, 8), field2(g, 15, 13), field2(g, 4.5, 8.5), field2(g, 1.7, 11.)
    cl = g.uniform(-hl, hl, 320); w = np.exp(g.normal(0, .9, 320)); own = g.choice(320, n, p=w / w.sum()); x0 = cl[own] + g.normal(0, .5, n) * np.exp(g.normal(0, .8, 320))[own]; x0 = np.clip(x0, -hl * .985, hl * .985); hx = crest(x0)
    # every thread is one stretch of the sheet; those over a foot reach the surface
    nf = np.argmin(np.abs(x0[:, None] - feet), 1); at = np.exp(-((x0 - feet[nf]) / (1.6 * fw[nf]))**2); down = g.random(n) < at * .9 + .06; hi = hx * g.random(n)**.42; lo = np.where(down, 0., np.minimum(hi * g.uniform(.1, .85, n), hi - 2.5)); lo = np.maximum(lo, 0); hi = np.maximum(hi, lo + 2.5)
    u = np.linspace(0, 1, m)[None]; z = lo[:, None] + (hi - lo)[:, None] * u; x = x0[:, None] + lean * z
    pull = np.clip(1 - z / (9 + 6 * at[:, None]), 0, 1)**1.6 * np.clip(1.15 - np.abs(x0 - feet[nf])[:, None] / 16, 0, 1); x = x + (feet[nf][:, None] + g.normal(0, .42, (n, 1)) * fw[nf][:, None] - x) * pull * .85
    for b, r, k, q in zip(bx, br, bz, bt): d = x - b - q * z; s = np.where(d == 0, 1, np.sign(d)); a = np.abs(d); R = r * (1 + .16 * lump(x, z)); x = x + s * (np.sqrt(a**2 + np.maximum(R**2 - (z * k)**2, 0)) - a) * np.exp(-(a / r)**2 * 1.1) * .85
    x = x + 2.6 * (slow(x, z) - slow(x, 0 * z)) + 1.0 * mids(x, z) + .28 * tiny(x, z) + .30 * TH.wave(g, n, m, 5) * u
    y = g.normal(0, 1, n)[:, None] * thick * (.35 + .65 * np.clip(z / 14, 0, 1)) + (field2(g, 30, 60)(x, z) * .055 * length + field2(g, 11, 40)(x, z) * 1.6)                                        # the sheet itself is folded
    # light and shade: large patches, streams, and knots that slide down at 10 km/s
    ph = g.random((n, 4)) * 2 * np.pi; lk = np.exp(g.normal(np.log([3.2, 5.0, 9., 1.7]), .3, (n, 4))); s = z + 10. * t; knot = sum(np.cos(2 * np.pi * s / lk[:, k:k + 1] + ph[:, k:k + 1]) for k in range(4)) / np.sqrt(2)
    lit = np.exp(.95 * patch(x, z) + .62 * patch2(x, z) + .75 * knot + g.normal(0, .85, (n, 1)) - 1.05) / (1 + np.exp(-3.2 * (occ(x + 3. * g.normal(size=(n, 1)), z) + .35 * patch(x, z) + .25)))
    for b, r, q, k_ in zip(bx, br, bt, bz):
        rim = np.sqrt((x - b - q * z)**2 + (z * k_)**2) / (r * (1 + .16 * lump(x, z))); lit = lit * (.04 + .96 * smoothstep(.80, 1.02, rim)) * (1 + .9 * np.exp(-((rim - 1.08) / .10)**2) * np.clip(.5 + .8 * lump(x + 9, z), 0, 1.6))
        for k in range(g.integers(1, 4)):                                                                                     # plumes, each on its own clock
            per = g.uniform(8, 15) / 60; age = (L.c.t / per + g.random()) % 1; p0 = b + g.uniform(-.55, .55) * r; z0 = np.sqrt(max(r * r - (p0 - b)**2, 0)); zt = z0 + 17 * age; wd = g.uniform(.9, 2.3); path = p0 + 1.3 * np.sin(z / g.uniform(4, 8) + g.random() * 6); head = np.exp(-(((x - path) / (1.7 * wd))**2 + ((z - zt) / (1.4 * wd))**2)); stem = np.exp(-((x - path) / wd)**2) * (z < zt) * (z > z0 - 2)
            lit = lit * (1 - .93 * np.maximum(stem, head) * np.sin(np.pi * min(age * 1.2 + .12, 1))**.5)
    ends = np.clip((1 - u) / .16, 0, 1) * np.where(down[:, None], 1, np.clip(u / .16, 0, 1)); edge = np.clip((hx[:, None] * 1.02 - z) / (.10 * height), .0, 1)**.7; fw_ = np.exp(g.normal(np.log(.34), .5, n)); wid = fw_[:, None] * (1 + .30 * np.sin(2 * np.pi * (u * g.uniform(.5, 2, (n, 1)) + g.random((n, 1))))) / 1.665
    # a tenth of the threads show the field itself: shallow dips strung between the columns near the top
    shade = patch2(x, z + 7); P = _place(mid, ax, sd, x, y, z, mm); tau = depth * .115 * lit * ends * edge; h1 = n // 130; xs = g.uniform(-.85 * hl, .85 * hl, h1); hs = crest(xs) * g.uniform(.45, 1.02, h1); sp = np.exp(g.normal(np.log(15), .45, h1)); v = u * 2 - 1; X = xs[:, None] + sp[:, None] * v; Z = hs[:, None] + (.10 * sp[:, None] + 1) * (v**2 - .3) + .4 * mids(X, hs[:, None]) + .35 * TH.wave(g, h1, m, 3); Y = g.normal(0, thick, (h1, 1)) + field2(g, 30, 60)(X, Z) * 1.
    under = np.min(np.sqrt((X[..., None] - bx)**2 + (Z[..., None] * .92)**2) / br, -1) > 1.1; Th = depth * .10 * np.exp(.8 * patch(X, Z) + .55 * TH.wave(g, h1, m, 6) + g.normal(-.4, .7, (h1, 1))) * (1 - v**2)**1.2 * under * np.clip((crest(X) * 1.08 - Z) / 4, 0, 1)
    P = np.concatenate([P, _place(mid, ax, sd, X, Y, Z, mm)]); tau = np.concatenate([tau, Th]); z = np.concatenate([z, Z]); shade = np.concatenate([shade, 0 * X]); wid = np.concatenate([wid, np.broadcast_to(np.exp(g.normal(np.log(.34), .3, h1))[:, None] / 1.665, X.shape)])
    r = 1 + np.maximum(z, 0) / mm; src = .165 * .5 * (1 - np.sqrt(np.maximum(1 - 1 / r**2, 0))) * np.exp(g.normal(0, .34, (len(P), 1)) + .22 * shade)        # light scattered from below: a share of the disc's line light that falls with height
    wm = wid / mm; em = tau / (wm * 1.7725); return np.concatenate([P, wm[..., None], em[..., None], (em * src)[..., None]], -1)


def layers(v, cam, k=5):
    """Split a sheet by distance into k groups, far to near, so that near threads cover far ones instead of averaging with them."""
    d = np.linalg.norm(v[:, v.shape[1] // 2, :3] - cam.eye, axis=1); o = np.argsort(-d); return [v[i] for i in np.array_split(o, k)]


def _place(mid, ax, sd, x, y, z, mm):
    """Along the spine, across it, and up, wrapped round the sphere."""
    d = unit(mid + (x / mm)[..., None] * ax + (y / mm)[..., None] * sd); return d * (1 + np.maximum(z, .02) / mm)[..., None]


def canopy(L, p, h=.0045): o = np.zeros((len(p), 3), np.float32); LIB.canopy_at(ct.byref(L.c), len(p), arr(p)[1], f32(h), o.ctypes.data_as(fp)); return unit(o.astype(float))


def in_view(cam, n, g, back=0.):
    """Even random points on the part of the sphere this camera sees."""
    D = np.linalg.norm(cam.eye); near = unit(cam.eye); e, f = TH.tangent_frame(near); cmin = max(1 / D - back, -1) if D > 1 else -1; half = np.hypot(cam.w, cam.h) / 2 * cam.pix; out = np.zeros((0, 3)); area = 2 * np.pi * (1 - cmin); tried = 0
    while len(out) < n and tried < 400:
        c = g.uniform(cmin, 1, 200000); a = g.uniform(0, 2 * np.pi, 200000); s = np.sqrt(1 - c * c); p = c[:, None] * near + s[:, None] * (np.cos(a)[:, None] * e + np.sin(a)[:, None] * f); d = p - cam.eye; z = d @ cam.f; ok = (np.abs(d @ cam.r) < z * cam.w / 2 * cam.pix * 1.06) & (np.abs(d @ cam.u) < z * cam.h / 2 * cam.pix * 1.06); out = np.concatenate([out, p[ok]]); tried += 1
    seen = len(out) / (tried * 200000) * area; return out[:n], seen


def fibrils(L, cam, per=.38, m=16, seed=0, most=150000):
    """Dark low-lying threads rooted in the bright network. A root is a clump of field where supergranules meet; its fibrils leave it like petals and bend into the canopy field.
    `per`: roots over a square Mm of network. Lengths 2-12 Mm, width 260 km (search extracts 1502.00295, 2509.18646)."""
    g = np.random.default_rng([L.star.seed, 92, seed]); mm = L.c.mm; p, area = in_view(cam, 400000, g); net = TH.network(L, p, .17); p = p[net > .35 + .5 * g.random(len(p))]; share = len(p) / 400000
    n = int(min(area * mm * mm * share * per, 9000)); root = p[:n]; num = np.clip(np.exp(g.normal(np.log(11), .7, len(root))).astype(int), 3, 60); num = (num * min(1, most / max(num.sum(), 1))).astype(int).clip(1); own = np.repeat(np.arange(len(root)), num); N = len(own); e, f = TH.tangent_frame(root)
    # petals: outward from the root, more of them on the side the canopy points to
    c = canopy(L, root); ca = np.arctan2(np.sum(c * f, 1), np.sum(c * e, 1)); a = ca[own] + g.normal(0, 1, N) * np.exp(g.normal(np.log(.75), .4, len(root)))[own] + np.pi * (g.random(N) < .32); d = np.cos(a)[:, None] * e[own] + np.sin(a)[:, None] * f[own]
    ln = np.exp(g.normal(np.log(5.6), .45, N)) * np.exp(g.normal(0, .25, len(root)))[own]; ln = np.clip(ln, 1.6, 17) / mm; q = unit(root[own] + d * (g.uniform(.1, 1.1, (N, 1)) / mm)); P = [q]; ds = (ln / (m - 1))[:, None]; bend = g.normal(0, .10, N)[:, None]
    for k in range(m - 1):
        if k % 3 == 0: b = canopy(L, q); b = b * np.where(np.sum(b * d, 1) < 0, -1, 1)[:, None]
        d = unit(d + .16 * b + bend * np.cross(q, d) * .35); d = unit(d - q * np.sum(q * d, 1, keepdims=True)); q = unit(q + d * ds); P.append(q)
    P = np.stack(P, 1); u = np.linspace(0, 1, m)[None]; rise = np.exp(g.normal(np.log(.8), .45, N))[:, None]; h = np.where(g.random((N, 1)) < .85, rise * np.sin(np.pi * np.minimum(u, .96))**.8, rise * 1.5 * u) + .12; P = P * (1 + h / mm)[..., None]
    # each fibril flows and fades over a few minutes
    life = np.exp(g.normal(np.log(.09), .4, N)); ph = (L.c.t / life + g.random(N)) % 1; alive = np.sin(np.pi * ph)**.6; w = np.exp(g.normal(np.log(.27), .30, N))[:, None] * (1.05 - .45 * u) / 1.665 / mm; tau = .42 * alive[:, None] * np.exp(g.normal(-.25, .7, N))[:, None] * np.exp(.35 * TH.wave(g, N, m, 4)) * np.clip(u / .10, 0, 1) * np.clip((1 - u) / .45, 0, 1); src = .070 * np.exp(g.normal(0, .15, (N, 1)) + .30 * np.exp(-u / .13)) * np.ones_like(u)
    em = tau / (w * 1.7725); return np.concatenate([P, np.broadcast_to(w, h.shape)[..., None], em[..., None], (em * src)[..., None]], -1)
