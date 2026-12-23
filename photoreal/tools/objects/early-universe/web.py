"""A seeded field of matter without edges, and the haloes that grow in it.

The linear density is a sum of octave bands. Each band has its own lattice of
hashed white noise and a kernel of finite reach, so a value depends only on
the seed and on nearby noise cells: any box, asked for in any order, gives the
same numbers, and space neither ends nor repeats (cell indices are 64-bit).
Displacements use the same noise with kernel i k / k^2, so the pull of very
distant matter arrives through the coarse bands.

Haloes are peaks of the field smoothed over a ladder of radii. A peak collapses
when its growth reaches the ellipsoidal barrier, so every halo carries the
growth factor D at which it forms, and the one at which a larger patch swallows
it. Merger trees at any time follow from geometry. No history is stored.

EXACT to kernel truncation: Gaussian statistics, linear displacement.
APPROXIMATE: second order displacement with a finite reach; halo masses
(peak-patch in the sense of Bond & Myers 1996), barrier tuned once.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
import scipy.fft as sf
from numba import njit, prange
import cosmology as co

TOP = 512.0          # coarsest noise spacing, cMpc; level 0
REACH = 28           # kernel reach in cells of its own band
import os
WORK = int(os.environ.get("EU_WORKERS", 4))


def spacing(level):
    return TOP / 2**level


@njit(parallel=True, cache=True)
def _noise(lo, n, band, seed):
    out = np.empty((n[0], n[1], n[2]), np.float32)
    m1, m2 = np.uint64(0xBF58476D1CE4E5B9), np.uint64(0x94D049BB133111EB)
    s30, s27, s31, s11 = np.uint64(30), np.uint64(27), np.uint64(31), np.uint64(11)
    for i in prange(n[0]):
        for j in range(n[1]):
            for k in range(n[2]):
                h = np.uint64(seed) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(band)
                for c in (lo[0] + i, lo[1] + j, lo[2] + k):
                    h = (h ^ np.uint64(c)) + np.uint64(0x9E3779B97F4A7C15)
                    h = (h ^ (h >> s30)) * m1
                    h = (h ^ (h >> s27)) * m2
                    h = h ^ (h >> s31)
                g = (h ^ (h >> s30)) * m1
                g = (g ^ (g >> s27)) * m2
                g = g ^ (g >> s31)
                u = (np.float64(h >> s11) + 0.5) / 9007199254740992.0
                v = np.float64(g >> s11) / 9007199254740992.0
                out[i, j, k] = np.sqrt(-2 * np.log(u)) * np.cos(2 * np.pi * v)
    return out


def white_noise(lo, n, band, seed):
    return _noise(np.array(lo, np.int64), np.array(n, np.int64), band, seed)


def _window2(k, band):
    """Squared band window; the bands sum to one."""
    kb = np.pi / (4 * spacing(band))
    u = np.log2(np.maximum(k, 1e-30) / kb)
    a = np.clip(np.abs(u), 0, 1)
    s = a * a * a * (a * (6 * a - 15) + 10)
    w = np.cos(np.pi / 2 * s) ** 2
    return np.where(u < 0, 1.0, w) if band == 0 else w


@lru_cache(maxsize=None)
def _kernels(band):
    """Real-space kernels (density, three displacements), cut to REACH cells."""
    h = spacing(band)
    n = 4 * REACH                       # periodic images stay outside the cut
    k1 = 2 * np.pi * np.fft.fftfreq(n, h)
    kx, ky, kz = np.meshgrid(k1, k1, k1, indexing="ij")
    k2 = kx * kx + ky * ky + kz * kz
    k = np.sqrt(k2)
    amp = np.sqrt(co.power(k) * _window2(k, band) / h**3)
    amp[0, 0, 0] = 0
    r1 = np.fft.fftfreq(n, 1 / n)
    x, y, z = np.meshgrid(r1, r1, r1, indexing="ij")
    r = np.sqrt(x * x + y * y + z * z)
    t = np.clip((REACH - r) / (0.35 * REACH), 0, 1)
    cut = t * t * (3 - 2 * t)
    out = []
    for f in (amp, *(1j * q * amp / np.where(k2 > 0, k2, 1) for q in (kx, ky, kz))):
        g = np.fft.ifftn(f).real * cut
        g = np.fft.fftshift(g)
        c = n // 2
        s = slice(c - REACH, c + REACH + 1)
        out.append(g[s, s, s].astype(np.float32))
    return out


def _convolve(a, kernels, pad):
    """Valid part of a * kernel for kernels of reach `pad`."""
    m = [sf.next_fast_len(s, real=True) for s in a.shape]
    fa = sf.rfftn(a, m, workers=WORK)
    for g in kernels:
        fg = sf.rfftn(g, m, workers=WORK)
        full = sf.irfftn(fa * fg, m, workers=WORK)
        # a[i] sits at i, kernel centre at pad: value for a-index i is full[i+pad]
        yield full[tuple(slice(2 * pad, s) for s in a.shape)].astype(np.float32)


def _lagrange(x_lo, n_out, ratio, src_lo, n_src):
    """Six-point interpolation matrix from a lattice `ratio` times coarser."""
    i = x_lo + np.arange(n_out)
    c = np.floor_divide(i, ratio)
    f = (i - c * ratio) / ratio
    W = np.zeros((n_out, n_src), np.float32)
    nodes = np.arange(-2, 4)
    for a in nodes:
        w = np.ones(n_out)
        for b in nodes:
            if b != a:
                w *= (f - b) / (a - b)
        W[np.arange(n_out), c + a - src_lo] = w
    return W


def linear(lo, n, level, seed, displacement=True, first=0):
    """delta (and psi) today, linear theory, on the lattice of `level`.

    lo, n: integer corner and size in cells of that level. Returns (4, *n):
    delta, then displacement in cMpc, both scaled to D = 1."""
    out = np.zeros((4 if displacement else 1, *n), np.float32)
    for band in range(first, level + 1):
        ratio = 2 ** (level - band)
        slo = [int(np.floor_divide(l, ratio)) - 2 for l in lo]
        shi = [int(np.floor_divide(l + m - 1, ratio)) + 4 for l, m in zip(lo, n)]
        sn = [b - a for a, b in zip(slo, shi)]
        w = white_noise([a - REACH for a in slo], [m + 2 * REACH for m in sn], band, seed)
        ker = _kernels(band)[: len(out)]
        W = [_lagrange(lo[a], n[a], ratio, slo[a], sn[a]) for a in range(3)]
        for c, v in enumerate(_convolve(w, ker, REACH)):
            if ratio == 1:
                v = v[tuple(slice(lo[a] - slo[a], lo[a] - slo[a] + n[a]) for a in range(3))]
            else:
                v = np.tensordot(W[0], v, (1, 0))
                v = np.moveaxis(np.tensordot(W[1], v, (1, 1)), 0, 1)
                v = np.tensordot(v, W[2], (2, 1))
            out[c] += v
    return out


def _d(f, axis, h):
    """Fourth-order difference; two cells at each edge are lost by the caller."""
    r = lambda s: np.roll(f, s, axis)
    return (8 * (r(-1) - r(1)) - (r(-2) - r(2))) / (12 * h)


@lru_cache(maxsize=None)
def _green(reach, h):
    r1 = np.arange(-reach, reach + 1)
    x, y, z = np.meshgrid(r1, r1, r1, indexing="ij")
    r2 = x * x + y * y + z * z
    r = np.sqrt(np.maximum(r2, 1))
    t = np.clip((reach - r) / (0.5 * reach), 0, 1)
    cut = t * t * (3 - 2 * t) * (r2 > 0)
    return [(q * cut / (4 * np.pi * r**3) * h).astype(np.float32) for q in (x, y, z)]


REACH2 = 20


def second_order(lo, n, level, seed):
    """psi2 (cMpc, for D2 = 1) on `level`, tides beyond REACH2 cells dropped."""
    p = REACH2 + 2
    psi = linear([a - p for a in lo], [m + 2 * p for m in n], level, seed)[1:]
    h = spacing(level)
    # psi = -grad phi, so phi_ij = -d psi_i / d x_j; signs cancel in the products
    xx, yy, zz = _d(psi[0], 0, h), _d(psi[1], 1, h), _d(psi[2], 2, h)
    xy, xz, yz = _d(psi[0], 1, h), _d(psi[0], 2, h), _d(psi[1], 2, h)
    s = xx * yy + xx * zz + yy * zz - xy * xy - xz * xz - yz * yz
    s = s[2:-2, 2:-2, 2:-2]
    return np.stack(list(_convolve(s, _green(REACH2, h), REACH2)))


# --- haloes -------------------------------------------------------------------
RADII = (2.5198421, 3.1748021, 4.0)          # cells; each step doubles the mass
BARRIER = (0.76, 0.30, 0.615)                # first two tuned to the halo counts, z = 0-10


@lru_cache(maxsize=None)
def _ball(R):
    """Solid sphere with edge cells weighted by coverage."""
    m = int(np.ceil(R + 0.5))
    s = (np.arange(8) + 0.5) / 8 - 0.5
    g = (np.arange(-m, m + 1)[:, None] + s).ravel()
    r2 = g[:, None, None] ** 2 + g[None, :, None] ** 2 + g[None, None, :] ** 2
    q = (r2 <= R * R).reshape(2 * m + 1, 8, 2 * m + 1, 8, 2 * m + 1, 8).mean((1, 3, 5))
    return m, (q / q.sum()).astype(np.float32)


@lru_cache(maxsize=None)
def _collapse_table(R):
    """delta today -> growth factor at collapse, for the ellipsoidal barrier."""
    a, b, g = BARRIER
    s = float(co.sigma_r(R))
    D = np.geomspace(1e-3, 12, 4000)
    need = a * co.DELTA_C * (1 + b * (s * D / co.DELTA_C) ** (2 * g)) / D
    stop = int(np.argmin(need))              # beyond this the barrier outruns growth
    return need[: stop + 1][::-1], D[: stop + 1][::-1]


def collapse_growth(delta, R):
    need, D = _collapse_table(R)
    return np.where(delta >= need[0], np.interp(delta, need, D), np.inf)


@dataclass
class Halos:
    """Every halo that ever forms, in Lagrangian space. Index arrays only."""
    q: np.ndarray            # Lagrangian place, cMpc from `origin`
    psi: np.ndarray          # first-order displacement of the patch
    psi2: np.ndarray
    R: np.ndarray            # Lagrangian radius
    M: np.ndarray
    D: np.ndarray            # growth factor when it collapses
    level: np.ndarray
    cell: np.ndarray         # integer address on its level (its identity)
    D_end: np.ndarray        # growth factor when a larger patch swallows it
    parent: np.ndarray       # that patch, or -1
    main: np.ndarray         # largest child: the same galaxy, earlier
    D_next: np.ndarray       # growth factor when twice the mass has collapsed here
    root: np.ndarray = None  # last patch of the main line: the galaxy's lasting name

    def __post_init__(self):
        r = np.arange(len(self.M))
        up = np.where((self.parent >= 0) & (self.main[np.maximum(self.parent, 0)] == r), self.parent, r)
        while True:                          # pointer jumping
            nxt = up[up]
            if np.array_equal(nxt, up):
                break
            up = nxt
        self.root = up

    def __len__(self):
        return len(self.M)

    def position(self, i, z):
        return self.q[i] + self.psi[i] * co.growth(z) + self.psi2[i] * co.growth2(z)

    def velocity(self, i, z):
        """Peculiar velocity, km/s."""
        a = 1 / (1 + z)
        f = co.growth_rate(z)
        hub = co.H0 * co.E(z)
        return a * hub * f * (self.psi[i] * co.growth(z) + 2 * self.psi2[i] * co.growth2(z))


def _peaks(f):
    c = f[1:-1, 1:-1, 1:-1]
    ok = np.ones(c.shape, bool)
    for i in range(3):
        for j in range(3):
            for k in range(3):
                if (i, j, k) != (1, 1, 1):
                    nb = f[i:f.shape[0] - 2 + i, j:f.shape[1] - 2 + j, k:f.shape[2] - 2 + k]
                    ok &= c > nb
    return np.argwhere(ok) + 1


def _refine(f, p):
    off = np.zeros((len(p), 3))
    for a in range(3):
        e = np.zeros(3, int)
        e[a] = 1
        l, m, r = (f[tuple((p + s * e).T)] for s in (-1, 0, 1))
        off[:, a] = np.clip((l - r) / (2 * (l - 2 * m + r) - 1e-30), -0.5, 0.5)
    return off


def peaks_at(lo, n, level, seed, D_max=1.3):
    """Peaks on one level whose cell lies in the box [lo, lo+n)."""
    h = spacing(level)
    pad = _ball(2 * RADII[0])[0] + 2
    f = linear([a - pad for a in lo], [m + 2 * pad for m in n], level, seed)
    rows = []
    # collapse of the next rung at the same place says how fast this one grows
    upper = {}
    for r in (*RADII, 2 * RADII[0]):
        m, ball = _ball(r)
        upper[r] = (next(iter(_convolve(f[0], [ball], m))), m)
    for r, nxt in zip(RADII, (*RADII[1:], 2 * RADII[0])):
        s0, m = upper[r]
        s = np.stack([s0, *(v for c in f[1:] for v in _convolve(c, [_ball(r)[1]], m))])
        p = _peaks(s[0])
        d = s[0][tuple(p.T)]
        D = collapse_growth(d, r * h)
        keep = D < D_max
        p, D = p[keep], D[keep]
        cell = p + m - pad + np.array(lo)
        inside = np.all((cell >= lo) & (cell < np.array(lo) + n), 1)
        p, D, cell = p[inside], D[inside], cell[inside]
        un, um = upper[nxt]
        u = tuple((p + m - um).T)
        Dn = np.maximum(collapse_growth(un[u], nxt * h), D * 1.02)
        rows.append((cell, (cell + _refine(s[0], p)) * h, s[1:][:, p[:, 0], p[:, 1], p[:, 2]].T,
                     np.full(len(p), r * h), D, np.full(len(p), level), Dn))
    return [np.concatenate(c) for c in zip(*rows)]


# Two patches of one rung closer than this many radii are one patch. The values
# differ because a finer lattice (relative to R) resolves more false maxima.
EXCLUDE = (1.0, 1.15, 1.3)
FLANK = 2.2


@njit(cache=True)
def _link(q, R, D, Dn, X, order, start, count, dims, size, qlo):
    """For each halo: the first larger patch over its centre to collapse."""
    n = len(R)
    end = np.full(n, np.inf)
    par = np.full(n, -1)
    near1 = np.full(n, FLANK)               # nearest patch of the next rung
    alt = np.full(n, -1)
    for j in range(n):                      # the possible swallower
        a = [0, 0, 0]
        b = [0, 0, 0]
        for c in range(3):
            a[c] = max(0, int((q[j, c] - FLANK * R[j] - qlo[c]) / size))
            b[c] = min(dims[c] - 1, int((q[j, c] + FLANK * R[j] - qlo[c]) / size))
        for x in range(a[0], b[0] + 1):
            for y in range(a[1], b[1] + 1):
                for w in range(a[2], b[2] + 1):
                    cc = (x * dims[1] + y) * dims[2] + w
                    for t in range(start[cc], start[cc] + count[cc]):
                        i = order[t]
                        # equals: the first to collapse owns the patch
                        if R[i] > R[j] * 1.001 or (R[i] > R[j] * 0.999 and D[j] >= D[i]):
                            continue
                        near = X[j] if R[i] > R[j] * 0.999 else R[j]
                        d2 = 0.0
                        for c in range(3):
                            d2 += (q[i, c] - q[j, c]) ** 2
                        if d2 < near * near and D[j] < end[i]:
                            end[i] = D[j]
                            par[i] = j
                        if R[j] > R[i] * 1.2 and R[j] < R[i] * 1.32 and D[j] < Dn[i] * 1.15:
                            d = np.sqrt(d2) / R[j]
                            if d < near1[i]:
                                near1[i], alt[i] = d, j
    # On the flank of a larger patch: twice the mass has collapsed here, but the
    # peak lies further than its radius away. The two have merged by then.
    for i in range(n):
        if alt[i] >= 0 and Dn[i] < end[i]:
            end[i] = max(Dn[i], D[alt[i]])
            par[i] = alt[i]
    return end, par


def link(q, R, D, Dn):
    rung = np.round(3 * np.log2(R / RADII[0] / TOP)).astype(int) % 3
    X = R * np.array(EXCLUDE)[rung]
    size = max(float(np.median(R)) * 2, 1e-6)
    qlo = q.min(0) - 1e-6
    dims = (np.floor((q.max(0) - qlo) / size).astype(np.int64) + 1)
    while np.prod(dims) > 2e7:
        size *= 1.5
        dims = (np.floor((q.max(0) - qlo) / size).astype(np.int64) + 1)
    c = np.floor((q - qlo) / size).astype(np.int64)
    key = (c[:, 0] * dims[1] + c[:, 1]) * dims[2] + c[:, 2]
    order = np.argsort(key, kind="stable")
    count = np.bincount(key, minlength=int(np.prod(dims)))
    start = np.concatenate([[0], np.cumsum(count)[:-1]])
    return _link(q, R, D, Dn, X, order, start, count, dims, size, qlo)


def halos(lo, size, finest, seed, coarsest=6, z_min=0.0, second=7):
    """All haloes with Lagrangian centre in the box `lo` + `size` (cMpc, on the
    coarsest lattice), from levels coarsest..finest, linked into trees."""
    D_max = float(co.growth(z_min)) * 1.02
    margin = RADII[-1] * spacing(coarsest)
    parts = []
    for lv in range(coarsest, finest + 1):
        h = spacing(lv)
        # larger patches reach in from outside the box
        m = RADII[-1] * h
        a = np.floor((np.array(lo) - m) / h).astype(int)
        b = np.ceil((np.array(lo) + size + m) / h).astype(int)
        parts.append(peaks_at(a.tolist(), (b - a).tolist(), lv, seed, D_max))
    cell, q, psi, R, D, lev, Dn = (np.concatenate(c) for c in zip(*parts))
    # never a halo of its own: a larger patch had already collapsed here
    end, _ = link(q, R, D, Dn)
    keep = end > D * 1.0001
    cell, q, psi, R, D, lev, Dn = (v[keep] for v in (cell, q, psi, R, D, lev, Dn))
    end, par = link(q, R, D, Dn)
    M = co.mass_in(R)
    n = len(M)
    main = np.full(n, -1)
    best = np.zeros(n)
    for i in np.argsort(-M):
        p = par[i]
        # the past of a patch must have formed before it
        if p >= 0 and M[i] > best[p] and D[i] < D[p]:
            best[p], main[p] = M[i], i
    # it turns into the larger patch the moment that one forms: never both
    j = main[main >= 0]
    end[j] = D[par[j]]
    # second order from a coarse lattice, interpolated linearly
    h2 = spacing(min(second, finest))
    a = np.floor(q.min(0) / h2).astype(int) - 1
    b = np.ceil(q.max(0) / h2).astype(int) + 2
    p2 = second_order(a.tolist(), (b - a).tolist(), min(second, finest), seed)
    from scipy.ndimage import map_coordinates
    c = (q / h2 - a).T
    psi2 = np.stack([map_coordinates(v, c, order=1) for v in p2], 1)
    return Halos(q, psi, psi2, R, M, D, lev, cell, end, par, main, Dn)


def alive(H, z):
    """Haloes that exist as separate objects at redshift z."""
    D = co.growth(z)
    return np.flatnonzero((H.D <= D) & (H.D_end > D))


def mass_now(H, i, z):
    """Smooth growth between one rung and the next: log M linear in log D,
    towards the patch that continues this halo."""
    D = float(co.growth(z))
    M = H.M[i].copy()
    p = H.parent[i]
    ok = (p >= 0) & (H.main[np.maximum(p, 0)] == i)
    t = np.zeros(len(i))
    j = p[ok]
    t[ok] = np.clip(np.log(D / H.D[i[ok]]) / np.log(H.D[j] / H.D[i[ok]]), 0, 1)
    M[ok] = np.exp((1 - t[ok]) * np.log(M[ok]) + t[ok] * np.log(H.M[j]))
    f = ~ok                                  # towards the next rung, still ahead
    k = i[f]
    t = np.clip(np.log(D / H.D[k]) / np.log(np.minimum(H.D_next[k], 20) / H.D[k]), 0, 1)
    # past that rung with no patch of its own: slow growth of the outskirts
    M[f] *= 2.0**t * np.maximum(D / np.maximum(H.D_next[k], H.D[k]), 1.0) ** 0.7
    # masses come from a ladder with steps of two: spread each line within its
    # step, by one factor for its whole life, so no rung shows in the counts
    r = H.root[i]
    u = _hash01(H.cell[r], rung(H, r))
    return M * 2.0 ** (u - 0.5)


def _hash01(cell, level):
    import galaxies
    return galaxies.hash01(galaxies.identity(level, cell, 1), 40)


# --- galaxies inside bigger haloes ------------------------------------------
@dataclass
class Members:
    """Galaxies at one moment: main ones and satellites. `name` indexes the
    halo line; `infall` is NaN for a main galaxy."""
    i: np.ndarray
    x: np.ndarray            # comoving, cMpc
    v: np.ndarray            # km/s
    M: np.ndarray            # own halo mass (at infall for satellites)
    growth: np.ndarray       # Msun/yr
    infall: np.ndarray
    host: np.ndarray
    fade: np.ndarray         # 1 to 0 over the last tenth of a merger


def _axis(ids, lane):
    import galaxies as ga
    u, p = 2 * ga.hash01(ids, lane) - 1, 2 * np.pi * ga.hash01(ids, lane + 1)
    s = np.sqrt(1 - u * u)
    return np.stack([s * np.cos(p), s * np.sin(p), u], 1)


def names(H, i, seed=1):
    """64-bit names from level, rung and cell of the last patch of the line."""
    import galaxies as ga
    r = H.root[i]
    return ga.identity(rung(H, r), H.cell[r], seed)


def rung(H, i):
    return np.round(3 * np.log2(TOP * RADII[0] / H.R[i])).astype(int)


def growth_rate_of(H, i, z):
    """Msun/yr: slope of this line's own path, drawn half-way to the mean."""
    import galaxies as ga
    t = float(co.age(z))
    dt = 0.05 * t
    z2 = float(co.z_at_age(min(t + dt, co.AGE)))
    z1 = float(co.z_at_age(t - dt))
    M = mass_now(H, i, z)
    own = np.maximum(mass_now(H, i, z2) - mass_now(H, i, z1), 0) / ((co.age(z2) - co.age(z1)) * 1e9)
    mean = ga.mean_growth(M, z)
    return np.sqrt(np.clip(own, 0.5 * mean, 5 * mean) * mean)


def members(H, z):
    D, t = float(co.growth(z)), float(co.age(z))
    a = alive(H, z)
    Ma = mass_now(H, a, z)
    # satellites: ended lines that were not the main one of their parent
    gone = np.flatnonzero((H.D_end <= D) & (H.D <= D) & (H.parent >= 0))
    gone = gone[H.main[H.parent[gone]] != gone]
    host = H.parent[gone].copy()
    for _ in range(64):
        up = H.D_end[host] <= D
        if not up.any():
            break
        host[up] = H.parent[host[up]]
    p = H.parent[gone]
    zin = co.z_at_growth(H.D_end[gone])
    tin = co.age(zin)
    ratio = np.maximum(H.M[p] / H.M[gone], 1.0)
    tdyn = 0.1 * co.GYR / co.E(zin)
    # Boylan-Kolchin, Ma & Quataert 2008, circularity drawn per galaxy
    ids = names(H, gone)
    import galaxies as ga
    eta = 0.3 + 0.6 * ga.hash01(ids, 50)
    tdf = 0.216 * tdyn * ratio**1.3 / np.log(1 + ratio) * np.exp(1.9 * eta)
    left = 1 - (t - tin) / tdf
    s = left > 0
    gone, host, zin, tin, tdyn, tdf, left, ids = (v[s] for v in (gone, host, zin, tin, tdyn, tdf, left, ids))
    xh = H.position(host, z)
    lookup = np.full(len(H), np.nan)
    lookup[a] = Ma
    rv = co.r200(np.where(np.isnan(lookup[host]), H.M[host], lookup[host]), z) * (1 + z)   # comoving
    # the orbit starts where the smooth motion left the galaxy, shrinks as it sinks
    start = np.empty((len(gone), 3))
    par = H.parent[gone]
    for q in range(0, len(gone), 200000):
        w = slice(q, q + 200000)
        zz = zin[w][:, None]
        rel = lambda k: H.q[k] + H.psi[k] * co.growth(zz) + H.psi2[k] * co.growth2(zz)
        start[w] = rel(gone[w]) - rel(par[w])
    r0 = np.linalg.norm(start, axis=1) + 1e-9
    e1 = start / r0[:, None]
    ax = np.cross(e1, _axis(ids, 51))
    e2 = ax / (np.linalg.norm(ax, axis=1) + 1e-9)[:, None]
    ph = 2 * np.pi * np.log1p((t - tin) / (4 * tdyn)) * 2.0
    rad = rv * np.sqrt(left) * (0.45 + 0.55 * eta[s])
    blend = np.exp(-3 * (t - tin) / tdyn)
    rad = rad * (1 - blend) + r0 * blend
    off = rad[:, None] * (e1 * np.cos(ph)[:, None] + e2 * np.sin(ph)[:, None])
    vc = co.v200(H.M[host], z) * np.sqrt(2) / 1.5
    vel = H.velocity(host, z) + vc[:, None] * (e2 * np.cos(ph)[:, None] - e1 * np.sin(ph)[:, None])
    Ms = H.M[gone]
    return Members(np.concatenate([a, gone]), np.concatenate([H.position(a, z), xh + off]),
                   np.concatenate([H.velocity(a, z), vel]), np.concatenate([Ma, Ms]),
                   np.concatenate([growth_rate_of(H, a, z), ga.mean_growth(Ms, z) * 0.5]),
                   np.concatenate([np.full(len(a), np.nan), zin]), np.concatenate([a, host]),
                   np.concatenate([np.ones(len(a)), np.clip(left / 0.1, 0, 1)]))
