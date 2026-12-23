"""Which stars are being lensed now? A function of (seed, camera, time) only: no history, no test of all pairs.

Unresolved lenses. Seen from one source star, lenses drift across the bundle of lines joining the star to possible
observers. For a square patch of observers, 2L wide, those that matter form a steady Poisson stream of straight tracks,
so the stream can be drawn from hashes: (cell of stars, class of lens, patch, slot of time) -> how many, and each one's
star, depth, mass, velocity, moment t0 and offset b. The camera may be anywhere in the patch and the answer is the exact
geometry, so parallax, Earth's orbit and flight are included. The patches move with the disc's rotation.

Where patches meet, both are used and each lens has its mass multiplied by s^2 or (1-s)^2. Rate goes as root mass, so the
rate is unchanged, every light curve is still that of a real lens, and nothing jumps.

Lenses near the camera, or named, are explicit objects: pairs() sweeps them through a hash of star directions."""
import numpy as np
import galaxy as G, multi
from galaxy import KINDS
from units import *

M32 = np.uint64(0xffffffff)


def pcg4d(a, b, c, d):
    """Bit-identical to src/rosse-core/rng.ts."""
    u = lambda v: np.asarray(v).astype(np.int64).astype(np.uint64) & M32
    x, y, z, w = np.broadcast_arrays(*(((u(v) * np.uint64(1664525) + np.uint64(1013904223)) & M32) for v in (a, b, c, d)))
    for r in range(2):
        x = (x + y * w) & M32; y = (y + z * x) & M32; z = (z + x * y) & M32; w = (w + y * z) & M32
        if r == 0: x, y, z, w = (v ^ (v >> np.uint64(16)) for v in (x, y, z, w))
    return x, y, z, w


def unit(*k): return tuple((v.astype(float) + .5) / 4294967296. for v in pcg4d(*k))
def fold(*k):
    h = np.uint64(0x811c9dc5)
    for v in k: h = pcg4d(h, v, 0x9e37, 0x79b9)[0]
    return h


def poisson(lam, u):
    """Inverse of the Poisson distribution; lam up to about 30."""
    lam, u = np.broadcast_arrays(np.asarray(lam, float), u); k = np.zeros(lam.shape, int); p = np.exp(-lam); c = p.copy(); go = u > c
    while go.any(): k[go] += 1; p = np.where(go, p * lam / np.maximum(k, 1), p); c = c + np.where(go, p, 0); go = go & (u > c) & (k < 400)
    return k


def step(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def tent(x, e): return step((x + e) / (2 * e)) * step((1 + e - x) / (2 * e))    # 1 on [0, 1], neighbours sum to 1


def companion(ident, m1):
    """Orbit of a companion star from the lens's id: (semi-major axis in AU, three angles, eccentricity). Log-normal separations,
    40 au and 1.5 dex above half a solar mass, 25 au and 1.3 dex below (star-planet-formation.md)."""
    k = fold(ident & 0xffffffff, 0, 11); a, b, c, d = unit(k, 0, 0, 0); i, j, l, _ = unit(k, 1, 0, 0); big = m1 > .5
    s = np.maximum(10**(np.where(big, np.log10(40.), np.log10(25.)) + np.where(big, 1.5, 1.3) * np.sqrt(-2 * np.log(a)) * np.cos(2 * np.pi * b)), .02)
    return s, i, j, l, .6 * c


def separation(ident, m1, m, t):
    """Companion minus primary on the sky at time t (days), AU, complex."""
    a, i, j, l, e = companion(ident, m1); return multi.orbit(t, a, a**1.5 / np.sqrt(m) * YR, np.arccos(2 * i - 1), 2 * np.pi * j, 2 * np.pi * l, e)


GROUPS = [(1e-6, 1e-4), (1e-4, 1e-2), (1e-2, .1), (.1, .5), (.5, 2.), (2., 40.)]   # solar masses
UMAX = 4.5                      # A - 1 = 0.004
VB = 900.                       # speed bound for proposals, km/s
CELL, CEDGE = 1., .01           # kpc, observer cells, and half their border as a share


class Field:
    """One galaxy's unresolved lenses. H: patch half-width in Einstein radii. pbh: share of the dark halo in primordial holes
    of mass mpbh (HYPOTHETICAL; default zero). explicit: radius (kpc) round the camera where lenses are real drawn objects."""
    def __init__(self, seed=7, H=60., pbh=0., mpbh=10., edge=.02, explicit=0.):
        self.seed, self.H, self.edge, self.pbh, self.mpbh, self.explicit = seed, H, edge, pbh, mpbh, explicit
        self.cls = []
        for lo, hi in GROUPS:
            t = {}
            for old in (False, True):
                m, n, k = G.CENSUS[old]; s = (m >= lo) & (m < hi); t[old] = (m[s], np.cumsum(n[s]) / n[s].sum(), k[s], n[s].sum())
            self.cls.append(dict(mmax=hi * 2, tab=t, dark=False))
        if pbh > 0: self.cls.append(dict(mmax=mpbh, tab=None, dark=True))
        self.tables = {}; self.stats = dict(raw=0, kept=0, lost=0., want=0., fast=0, slots=0)

    # --- number of lenses of a class per cubic AU
    def number(self, c, p):
        rho = G.density(p) / KPC_AU**3
        if c['dark']: return (rho[4] * self.pbh / self.mpbh)[None]
        return np.stack([rho[i] * c['tab'][G.OLD[i]][3] for i in range(4)])

    def bound(self, ci, cell, centre, key, ends):
        """Upper envelope of the lens density along the lines from a cell of stars to an observer cell; 48 steps."""
        k = (ci, key, tuple(centre))
        if k in self.tables: return self.tables[k]
        D = np.linalg.norm(centre - cell); f = np.linspace(0, 1, 97); off = np.array([[0, 0, 0]] + [[a, b, c] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]) * CELL / 2
        n = np.max([self.number(self.cls[ci], a + (centre + o - a) * f[:, None]).sum(0) for o in off for a in ends], 0)
        n = np.maximum(np.maximum(n[:-1:2], n[1::2]), n[2::2]) * 1.25
        w = n * (np.arange(48) + .5); self.tables[k] = (D, n, np.cumsum(w) / max(w.sum(), 1e-300), w.sum() / 48**2)
        return self.tables[k]

    def candidates(self, stars, cam, t0, t1, vcam=None):
        """All tracks that could matter between t0 and t1 (days) to a camera at cam (at the middle time), moving with vcam.
        The window is cut, for each class, into pieces in which the camera crosses at most a quarter of a patch.
        stars: dict(x, v, cell) with positions (kpc) at t = 0, velocities (km/s) and integer cell of each star."""
        X, V, cells = stars['x'], stars['v'], stars['cell']; order = np.argsort(cells, kind='stable'); ids, first, cnt = np.unique(cells[order], return_index=True, return_counts=True)
        q = cam / CELL + .37; base = np.floor(q - .5).astype(int); fr = q - .5 - base; out = []
        sx = step((fr - .5) / (2.6 * CEDGE) + .5)                     # is the upper observer cell in use, with a margin
        for corner in range(8):
            bit = np.array([corner >> i & 1 for i in range(3)]); s = np.where(bit, sx, 1 - sx)
            if (s <= 0).any(): continue
            c = base + bit; C = (c + .13) * CELL; vC = G.kinematics(C[None], np.array([G.THIN]))[0][0]
            for cid, f0, n in zip(ids, first, cnt):
                mem = order[f0:f0 + n]; mid = X[mem].mean(0)
                for ci, cl in enumerate(self.cls):
                    L = self.H * np.sqrt(4 * RG * cl['mmax'] * np.linalg.norm(C - mid) * KPC_AU); dv = np.zeros(3) if vcam is None else np.asarray(vcam, float)
                    m = max(int(np.ceil((t1 - t0) * (np.linalg.norm(dv - vC) if vcam is not None else 0) * KMS / (.5 * L))), 1); h = (t1 - t0) / m
                    for w in range(m):
                        a = t0 + w * h; path = [(t, cam + dv * ((t - (t0 + t1) / 2) * KMS / KPC_AU)) for t in ((a, a + h / 2, a + h) if m > 1 or h > 0 else (a,))]
                        out.append(self._stream(ci, cl, cid, mem, mid, X, V, c, C, vC, L, path))
        out = [o for o in out if o is not None]
        if not out: return None
        c = {k: np.concatenate([o[k] for o in out]) for k in out[0]}; _, one = np.unique(np.stack([c['id'], c['star']]), axis=1, return_index=True)
        return {k: v[one] for k, v in c.items()}

    def _stream(self, ci, cl, cid, mem, mid, X, V, c, C, vC, L, path):
        D, nb, cdf, W = self.bound(ci, mid, C, (cid,), np.stack([X[mem].min(0), mid, X[mem].max(0)])); DA = D * KPC_AU; ta, tb = path[0][0], path[-1][0]   # L: patch half-width on the observer plane, AU
        # tracks per day: integral of n(x) 2 (L sqrt2 x/D) VB dx over depth, for all stars of the cell
        lam = len(mem) * W * DA * 2 * np.sqrt(2) * L * VB * KMS
        slot = min(8 / max(lam, 1e-30), 4e6); reach = 1.5 * L / (60. * KMS)     # tracks slower than 60 km/s at the patch edge are cut
        a, b = int(np.floor((ta - reach) / slot)), int(np.floor((tb + reach) / slot)); self.stats['slots'] += b - a + 1
        j = np.arange(a, b + 1); key = fold(self.seed, cid, ci, c[0], c[1], c[2]); hi = j >> 32
        N = poisson(lam * slot, unit(key, j, hi, 0)[0]); j = np.repeat(j, N); hi = np.repeat(hi, N)
        if not len(j): return None
        r = np.arange(len(j)) - np.repeat(np.cumsum(N) - N, N); self.stats['raw'] += len(j)
        k2 = fold(key, j, hi, r); us, ut, ux, _ = unit(k2, 1, 0, 0)
        i = mem[np.minimum((us * len(mem)).astype(int), len(mem) - 1)]; tm = (j + ut) * slot
        d = np.searchsorted(cdf, ux).clip(0, 47); lo = np.where(d > 0, cdf[d - 1], 0); g = (ux - lo) / np.maximum(cdf[d] - lo, 1e-300)
        x = np.sqrt(d * d + g * (2 * d + 1)) / 48                 # depth from the source, in units of D
        # plane through the observer cell's centre, square to the line from the star; patch lattice offset by star
        S = X[i] + V[i] * (tm * KMS / KPC_AU)[:, None]; Ct = C + vC * (tm * KMS / KPC_AU)[:, None]
        line = C - X[i]; Ds = np.linalg.norm(line, axis=1); n = line / Ds[:, None]
        e1 = np.stack([-n[:, 1], n[:, 0], 0 * n[:, 0]], -1); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(n, e1)
        # patches in use at the middle of the window, with a margin; state() finds the exact share at each moment
        h = fold(self.seed, 77, i); o1, o2 = unit(h, 5, ci, 0)[:2]
        G2 = [self._lattice(p, t, C, vC, V[i], n, e1, e2, Ds, L, o1, o2) for t, p in path]; g1, g2 = G2[len(G2) // 2]
        out = []
        for ax in (-1, 0, 1):
            for ay in (-1, 0, 1):
                i1, i2 = np.floor(g1) + ax, np.floor(g2) + ay
                on = np.any([tent(a - i1, 1.5 * self.edge) * tent(b - i2, 1.5 * self.edge) > 0 for a, b in G2], 0)
                if on.any(): out.append(self._place(cl, on, i, tm, x, S, Ct, e1, e2, n, Ds, ((i1 + .5 - o1) * 2 * L, (i2 + .5 - o2) * 2 * L), (i1, i2), (o1, o2), c, vC, L, k2, V, d, nb))
        out = [o for o in out if o is not None]
        return {k: np.concatenate([o[k] for o in out]) for k in out[0]} if out else None

    def _place(self, cl, on, i, tm, x, S, Ct, e1, e2, n, Ds, cen, idx, org, c, vC, L, k2, V, d, nb):
        k3 = fold(k2[on], idx[0][on], idx[1][on])                 # each patch has its own lenses
        ub, ua, up, um = unit(k3, 1, 1, 0); _, uv, u5, u6 = unit(k3, 2, 1, 0); g1, g2, g3, g4 = unit(k3, 3, 1, 0)
        i, tm, x, S, Ct, e1, e2, n, Ds, d = (v[on] for v in (i, tm, x, S, Ct, e1, e2, n, Ds, d)); c1, c2 = cen[0][on], cen[1][on]
        P = Ct + ((c1 / KPC_AU)[:, None] * e1 + (c2 / KPC_AU)[:, None] * e2)  # this patch's own observer, moving with the disc
        Y = S + (P - S) * x[:, None]
        N = self.number(cl, Y); tot = N.sum(0); self.stats['lost'] += float((np.maximum(tot - nb[d], 0) / nb[d]).sum()); self.stats['want'] += float((tot / nb[d]).sum()); keep = ua * nb[d] < tot
        comp = np.full(len(i), G.DARK) if cl['dark'] else (np.cumsum(N, 0) / np.maximum(tot, 1e-300) < up).sum(0).clip(0, 3)
        M = np.full(len(i), self.mpbh); kind = np.full(len(i), G.PBH)
        if not cl['dark']:
            for old in (False, True):
                s = np.array(G.OLD)[comp] == old; m, cdf, k, _ = cl['tab'][old]
                if len(m) and s.any(): q = np.searchsorted(cdf, um[s]).clip(0, len(m) - 1); M[s] = m[q]; kind[s] = k[q]
        z = np.sqrt(-2 * np.log(g1)), np.sqrt(-2 * np.log(g3)); a, b = 2 * np.pi * g2, 2 * np.pi * g4
        gs = np.stack([z[0] * np.cos(a), z[0] * np.sin(a), z[1] * np.cos(b)], -1); vl = G.velocity(Y, comp, gs)
        kick = np.where(kind == G.NS, 190., np.where(kind == G.BH, 50., 0.)); h1, h2, h3, _ = unit(k3, 4, 1, 0)
        rr = np.sqrt(-2 * np.log(h1)) * kick; cz = 2 * h2 - 1; vl = vl + rr[:, None] * np.stack([np.sqrt(1 - cz * cz) * np.cos(2 * np.pi * h3), np.sqrt(1 - cz * cz) * np.sin(2 * np.pi * h3), cz], -1)
        vr = vl - (V[i] * (1 - x[:, None]) + vC * x[:, None]); vr = vr - (vr * n).sum(1)[:, None] * n; sp = np.linalg.norm(vr, axis=1)
        self.stats['fast'] += int((sp > VB).sum()); keep &= uv * VB < sp
        t1 = vr / np.maximum(sp, 1e-9)[:, None]; t2 = np.cross(n, t1); off = (2 * ub - 1) * np.sqrt(2) * L * x
        Y = Y + (off / KPC_AU)[:, None] * t2                      # closest approach to the patch's middle, at tm
        two = (kind == G.STAR) & (u5 < G.multiplicity(np.maximum(M, .08))); q = np.where(two, .1 + .9 * u6, 0.)
        # A pair wider than twice its ring is two lenses, each on its own track; a closer one is one lens at the centre of mass.
        # The ring used for this choice is the patch observer's, so the choice never changes with the camera
        idn = k3.astype(np.int64); w = np.zeros(len(i), complex); s = np.where(two)[0]; w[s] = separation(idn[s], M[s], (M * (1 + q))[s], tm[s])
        wide = two & (np.abs(w) > 2 * np.sqrt(4 * RG * M * (1 + q) * x * (1 - x) * Ds * KPC_AU)); part = wide.astype(int)
        o = dict(star=i, y=Y, v=vl, tm=tm, m=np.where(wide, M, M * (1 + q)), m1=M, part=part, kind=kind, q=q, id=idn, x=x, n=n, e1=e1, e2=e2, Dc=Ds, L=np.full(len(i), L), i1=idx[0][on], i2=idx[1][on],
                 o1=org[0][on], o2=org[1][on], c=np.tile(c, (len(i), 1)), vC=np.tile(vC, (len(i), 1)))
        self.stats['kept'] += int(keep.sum()); o = {k: v[keep] for k, v in o.items()}; h = np.where(o['part'] == 1)[0]
        if len(h):
            b = {k: v[h].copy() for k, v in o.items()}; b['m'] = b['m1'] * b['q']; b['part'][:] = 2; b['id'] = b['id'] + (1 << 33)   # y stays the pair's centre of mass
            o = {k: np.concatenate([o[k], b[k]]) for k in o}
        return o

    def _lattice(self, cam, t, C, vC, vs, n, e1, e2, Ds, L, o1, o2):
        """Camera's place on the patch lattice: projected through the star onto the plane at the observer cell's centre."""
        # star -> camera, scaled to reach the plane; the plane's centre moves by vC, the star by vs
        k = np.asarray(t * KMS / KPC_AU)[..., None]; dv = (vC - vs) * k; q = cam - C + n * Ds[:, None] - vs * k
        f = (Ds + (dv * n).sum(-1)) / np.maximum((q * n).sum(-1), 1e-9); a = q * f[:, None] - n * Ds[:, None] - dv; p1, p2 = (a * e1).sum(-1), (a * e2).sum(-1)
        return p1 * KPC_AU / (2 * L) + o1, p2 * KPC_AU / (2 * L) + o2

    def share(self, c, cam, t):
        """Mass factor of each lens: 1 inside its patch, s^2 in the borders. Depends on camera and time only."""
        C = (c['c'] + .13) * CELL; vs = self._vs[c['star']]
        g1, g2 = self._lattice(cam, t, C, c['vC'], vs, c['n'], c['e1'], c['e2'], c['Dc'], c['L'], c['o1'], c['o2'])
        return (tent(g1 - c['i1'], self.edge) * tent(g2 - c['i2'], self.edge) * np.prod(tent(np.broadcast_to(np.asarray(cam, float), C.shape) / CELL + .37 - c['c'], CEDGE), -1))**2

    # --- evaluation
    def state(self, c, stars, cam, t, pull=True):
        """Lens minus sight line (vector, AU at the lens), R_E and distances of every candidate at time t. Exact geometry.
        pull: count the steady bend by the other star of a wide pair, which moves the point of best alignment."""
        self._vs = stars['v']; i = c['star']; T = np.asarray(t * KMS / KPC_AU)[..., None]; S = stars['x'][i] + stars['v'][i] * T; Y = c['y'] + c['v'] * ((t - c['tm']) * KMS / KPC_AU)[:, None]
        h = np.where(c['part'] > 0)[0]
        if len(h):                                                # stars of wide pairs move on their orbits about the track
            q = c['q'][h]; w = separation(c['id'][h], c['m1'][h], c['m1'][h] * (1 + q), np.broadcast_to(t, len(Y))[h]); one = c['part'][h] == 1
            d = np.where(one, -q, 1.) / (1 + q) * w / KPC_AU; Y[h] += d.real[:, None] * c['e1'][h] + d.imag[:, None] * c['e2'][h]
        r = cam - S; D = np.linalg.norm(r, axis=1); n = r / D[:, None]; a = Y - S; s = (a * n).sum(1); off = a - s[:, None] * n; dl = D - s
        ok = (s > 0) & (dl > 0); m = c['m'] * self.share(c, cam, t)
        if self.explicit > 0: m = m * (1 - near_share(dl, self.explicit))
        re = np.sqrt(np.maximum(4 * RG * m * np.where(ok, s * dl / D, 0) * KPC_AU, 1e-30))
        off = off * KPC_AU
        if pull and len(h): d = np.where(one, q, -1 / q) / np.conj(w) * re[h]**2; off[h] += d.real[:, None] * c['e1'][h] + d.imag[:, None] * c['e2'][h]
        return off, re, dl, D, ok & (re > 1e-14)

    def active(self, stars, cam, t, cand=None, umax=UMAX):
        """Lenses acting now: list of (star, u, candidate)."""
        c = self.candidates(stars, cam, t, t) if cand is None else cand
        if c is None: return dict(star=np.zeros(0, int), u=np.zeros(0), cand=np.zeros(0, int))
        off, re, dl, D, ok = self.state(c, stars, cam, t); u = np.linalg.norm(off, axis=1) / re; s = np.where(ok & (u < umax))[0]
        return dict(star=c['star'][s], u=u[s], cand=s, off=off[s], re=re[s], dl=dl[s], ds=D[s], id=c['id'][s])

    def events(self, stars, cam, t0, t1, vcam=G.VSUN, umax=1., c=None):
        """Every peak in [t0, t1) for a camera at cam (at t0) moving with vcam: the finder's list."""
        vc = np.asarray(vcam) * KMS / KPC_AU; c = self.candidates(stars, cam + vc * (t1 - t0) / 2, t0, t1, vcam) if c is None else c
        if c is None: return None
        f = lambda t: self.state(c, stars, cam + vc * (np.asarray(t)[..., None] - t0), t)
        t = np.full(len(c['star']), (t0 + t1) / 2.); h = 1.
        for _ in range(4):                                        # tracks are straight to a part in 1e6
            a, re, *_ = f(t - h); b, *_ = f(t + h); v = (b - a) / (2 * h); t = t - ((a + b) / 2 * v).sum(1) / np.maximum((v * v).sum(1), 1e-300); t = np.clip(t, t0 - 1e6, t1 + 1e6)
        off, re, dl, D, ok = f(t); u0 = np.linalg.norm(off, axis=1) / re; s = np.where(ok & (u0 < umax) & (t >= t0) & (t < t1))[0]; s = s[np.argsort(t[s])]
        sp = np.linalg.norm(v, axis=1)
        return dict(star=c['star'][s], t0=t[s], u0=u0[s], te=(re / sp)[s], kind=c['kind'][s], m=c['m'][s], dl=dl[s], ds=D[s], q=c['q'][s], m1=c['m1'][s], part=c['part'][s], id=c['id'][s], cand=s, re=re[s])

    def path(self, c, stars, cam, k, t, vcam=G.VSUN, tcam=0.):
        """Source place relative to lens k (its own star, or the pair's centre of mass), in Einstein radii at the peak, axes e1, e2.
        Plain geometry, for use with systems.System, which holds the companion itself."""
        t = np.atleast_1d(np.asarray(t, float)); one = {q: np.repeat(v[k:k + 1], len(t), 0) for q, v in c.items()}
        off, re, *_ = self.state(one, stars, cam + np.asarray(vcam) * ((t - tcam) * KMS / KPC_AU)[:, None], t, pull=False); r = re[len(t) // 2]
        return -((off * one['e1']).sum(1) + 1j * (off * one['e2']).sum(1)) / r, r


def near_share(dl, R):
    """Mass share of a lens at distance dl from the camera that belongs to the drawn objects; the hidden crowd has the rest."""
    return 1 - step((dl / R - .8) / .4)


# --- explicit lenses -------------------------------------------------------------------------------
def pairs(lens, stars, cam, t0, t1, vcam=G.VSUN, umax=UMAX, near=0.):
    """Every (lens, star, t of closest approach, least u) with u < umax in [t0, t1], by a hash of star directions.
    lens: dict(x, v, m) at t = 0. Each lens's strip across the sky is walked in steps of one hash cell.
    near: radius (kpc) inside which lenses are drawn objects; their mass fades to zero across it, as the crowd's fades in."""
    if near > 0: lens = dict(lens, m=lens['m'] * near_share(np.linalg.norm(lens['x'] - cam, axis=1), near)); keep = np.where(lens['m'] > 0)[0]; lens = {k: v[keep] for k, v in lens.items()}
    k = KMS / KPC_AU; at = lambda o, t: o['x'] + o['v'] * (t * k); c0, c1 = cam, cam + np.asarray(vcam) * k * (t1 - t0)
    def dirs(o, t, c): d = at(o, t) - c; r = np.linalg.norm(d, axis=1); return d / r[:, None], r
    s0, D0 = dirs(stars, t0, c0); s1, _ = dirs(stars, t1, c1); l0, d0 = dirs(lens, t0, c0); l1, _ = dirs(lens, t1, c1)
    slip = np.linalg.norm(s1 - s0, axis=1).max(); th = np.sqrt(4 * RG * lens['m'] / (d0 * KPC_AU)) * umax      # widest possible ring
    span = np.sort(np.ptp(s0, axis=0))[1:]; h = max(np.sqrt(span[0] * span[1] / max(len(s0), 1)), 1e-9); key = lambda g: (g[:, 0] * 73856093) ^ (g[:, 1] * 19349663) ^ (g[:, 2] * 83492791)
    ks = key(np.floor((s0 + s1) / 2 / h).astype(np.int64)); o = np.argsort(ks); ks = ks[o]; found = []; tests = 0
    pad = th + slip; nst = np.ceil(np.linalg.norm(l1 - l0, axis=1) / h).astype(int) + 1; L = np.repeat(np.arange(len(nst)), nst)
    f = (np.arange(len(L)) - np.repeat(np.cumsum(nst) - nst, nst) + .5) / nst[L]; P = l0[L] + (l1[L] - l0[L]) * f[:, None]; R = int(np.ceil((pad.max() + .87 * h) / h)); cells = set()
    g = np.arange(-R, R + 1); O = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
    for a in O:
        q = np.floor(P / h).astype(np.int64) + a; hit = np.linalg.norm((q + .5) * h - P, axis=1) < (pad[L] + 1.4 * h); kk = key(q[hit]); LL = L[hit]
        lo, hi = np.searchsorted(ks, kk), np.searchsorted(ks, kk, 'right'); n = hi - lo; tests += int(n.sum())
        if n.sum(): j = np.repeat(lo, n) + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n); found.append(np.stack([np.repeat(LL, n), o[j]], -1))
    if not found: return np.zeros((0, 2), int), np.zeros(0), np.zeros(0), tests
    p = np.unique(np.concatenate(found), axis=0); t, u = closest(lens, stars, p, cam, t0, t1, vcam); s = u < umax; p = np.stack([keep[p[:, 0]], p[:, 1]], -1) if near > 0 else p; return p[s], t[s], u[s], tests


def closest(lens, stars, p, cam, t0, t1, vcam=G.VSUN):
    k = KMS / KPC_AU; vc = np.asarray(vcam) * k; a, b = p[:, 0], p[:, 1]
    def off(t):
        c = cam + vc * (t[:, None] - t0); S = stars['x'][b] + stars['v'][b] * k * t[:, None]; Y = lens['x'][a] + lens['v'][a] * k * t[:, None]
        r = S - c; D = np.linalg.norm(r, axis=1); n = r / D[:, None]; y = Y - c; d = (y * n).sum(1); re = np.sqrt(np.maximum(4 * RG * lens['m'][a] * d * (D - d) / D * KPC_AU, 1e-30))
        return (y - d[:, None] * n) * KPC_AU, re, (d > 0) & (d < D)
    t = np.full(len(p), (t0 + t1) / 2.)
    for _ in range(4): x, *_ = off(t - 1); y, *_ = off(t + 1); v = (y - x) / 2; t = np.clip(t - ((x + y) / 2 * v).sum(1) / np.maximum((v * v).sum(1), 1e-300), t0, t1)
    x, re, ok = off(t); return t, np.where(ok, np.linalg.norm(x, axis=1) / re, np.inf)


def star_field(l, b, half, n, seed=3, beta=1.):
    """A test catalogue: n stars within a square of half-width `half` degrees, grouped in cells about 1 degree by 0.5 kpc."""
    rng = np.random.default_rng(seed); D, v = G.draw_sources(l, b, n, rng, beta); L = l + rng.uniform(-half, half, n) / np.cos(np.deg2rad(b)); B = b + rng.uniform(-half, half, n)
    cell = np.floor(D / .5).astype(int); return dict(x=G.SUN + D[:, None] * G.direction(L, B), v=v, cell=cell, l=L, b=B, D=D)
