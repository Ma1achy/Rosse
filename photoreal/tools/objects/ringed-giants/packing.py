"""One small periodic block of touching ice pieces, made once from a seed: the grid that fills every ring.

Pieces are drawn from the ring's own size law, grown on to each other as loose heaps, then pushed apart until none overlaps (position-based
relaxation on a cell list) while a weak pull holds them to the ring plane. The block repeats across the ring. It never looks repeated, because
a piece is present only where the local depth asks for it (its `rank` against the wake field) and its shape is drawn from its world cell.
EXACT: no two bounding balls overlap by more than the stated contact depth. APPROXIMATE: a packing, not a collision simulation."""
import numpy as np, os, hashlib
from numba import njit
from scene import vn3
CONTACT = .93                                                         # two pieces touch when centres are this share of the summed radii apart: lumps reach .86 to 1 of the ball
def radii(rng, area, a, b, q):
    """Radii from n(r) ~ r^-q between a and b until their cross-sections add to `area`, largest first."""
    m2 = (b**(3 - q) - a**(3 - q)) / (3 - q) / ((b**(1 - q) - a**(1 - q)) / (1 - q)) if abs(q - 3) > 1e-6 else np.log(b / a) / ((b**-2. - a**-2.) / -2.)
    n = int(area / (np.pi * m2) * 1.5) + 20; u = (np.arange(n) + rng.random(n)) / n; r = (a**(1 - q) + u * (b**(1 - q) - a**(1 - q)))**(1 / (1 - q)); rng.shuffle(r); k = np.searchsorted(np.cumsum(np.pi * r * r), area); return np.sort(r[:k + 1])[::-1]
@njit(cache=True)
def cells(P, L, cs, nz, z0, reach):
    """Lists of the pieces whose balls touch each cell. Periodic in x and y."""
    n = int(round(L / cs)); cnt = np.zeros(n * n * nz + 1, np.int64)
    for pas in range(2):
        if pas == 1:
            st = np.zeros(n * n * nz + 1, np.int64)
            for i in range(n * n * nz): st[i + 1] = st[i] + cnt[i]
            it = np.zeros(st[-1], np.int32); fill = st.copy()
        for p in range(P.shape[0]):
            r = P[p, 3] * reach; a0, a1, b0, b1, c0, c1 = int(np.floor((P[p, 0] - r) / cs)), int(np.floor((P[p, 0] + r) / cs)), int(np.floor((P[p, 1] - r) / cs)), int(np.floor((P[p, 1] + r) / cs)), max(int(np.floor((P[p, 2] - r - z0) / cs)), 0), min(int(np.floor((P[p, 2] + r - z0) / cs)), nz - 1)
            for i in range(a0, a1 + 1):
                for j in range(b0, b1 + 1):
                    for k in range(c0, c1 + 1):
                        dx = max(i * cs - P[p, 0], 0., P[p, 0] - (i + 1) * cs); dy = max(j * cs - P[p, 1], 0., P[p, 1] - (j + 1) * cs); dz = max(z0 + k * cs - P[p, 2], 0., P[p, 2] - z0 - (k + 1) * cs)
                        if dx * dx + dy * dy + dz * dz > r * r: continue
                        q = ((i % n) * n + j % n) * nz + k
                        if pas == 0: cnt[q] += 1
                        else: it[fill[q]] = p; fill[q] += 1
    return st, it
@njit(cache=True)
def relax(P, L, st, it, cs, nz, z0, sub, pull, contact):
    """Push overlapping pairs apart, the lighter one further; pull weakly to the plane. Returns the worst overlap left (share of the smaller radius)."""
    n = int(round(L / cs)); worst = 0.
    for s in range(sub):
        worst = 0.
        for p in range(P.shape[0]): P[p, 2] *= 1 - pull
        for q in range(n * n * nz):
            for a in range(st[q], st[q + 1]):
                i = it[a]
                for b in range(a + 1, st[q + 1]):
                    j = it[b]; dx, dy, dz = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1], P[j, 2] - P[i, 2]; dx -= L * np.round(dx / L); dy -= L * np.round(dy / L); d = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; o = (P[i, 3] + P[j, 3]) * contact - d
                    if o <= 0: continue
                    worst = max(worst, o / min(P[i, 3], P[j, 3])); mi, mj = P[i, 3]**3, P[j, 3]**3; w = mj / (mi + mj); k = .9 * o / d
                    P[i, 0] -= dx * k * w; P[i, 1] -= dy * k * w; P[i, 2] -= dz * k * w; P[j, 0] += dx * k * (1 - w); P[j, 1] += dy * k * (1 - w); P[j, 2] += dz * k * (1 - w)
    return worst
@njit(cache=True)
def trim(P, L, st, it, cs, nz, contact):
    """Whatever overlap is left is taken off the smaller piece, so none remains."""
    for q in range(st.size - 1):
        for a in range(st[q], st[q + 1]):
            for b in range(a + 1, st[q + 1]):
                i, j = it[a], it[b]; dx, dy, dz = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1], P[j, 2] - P[i, 2]; dx -= L * np.round(dx / L); dy -= L * np.round(dy / L); d = np.sqrt(dx * dx + dy * dy + dz * dz)
                if d < (P[i, 3] + P[j, 3]) * contact:
                    k = i if P[i, 3] < P[j, 3] else j; P[k, 3] = max(min(P[k, 3], d / contact - P[i + j - k, 3]), 0.)
class Tile:
    """pack: arrays for the tracer. tau: depth of the full block; its pieces are thinned to the depth asked for."""
    def __init__(s, seed, L, a, b, q, tau, sig, cs, grow=.6, steps=50):
        s.L, s.cs, s.tau = L, cs, tau; key = hashlib.md5(repr((seed, L, a, b, q, tau, sig, cs, grow, steps, CONTACT, 5)).encode()).hexdigest()[:12]; fn = os.path.join(os.environ.get('ROSSE_GIANT_CACHE', '/tmp'), f'tile-{key}.npz')
        if os.path.exists(fn): z = np.load(fn); s.P, s.rank, s.st, s.it, s.nz, s.z0, s.worst = z['P'], z['rank'], z['st'], z['it'], int(z['nz']), float(z['z0']), float(z['worst']); return
        g = np.random.default_rng(seed); r = radii(g, tau * L * L, a, b, q); n = r.size; P = np.zeros((n, 4)); P[:, 3] = r; P[:, :2] = g.uniform(0, L, (n, 2)); P[:, 2] = np.clip(g.normal(0, 1, n), -2, 2) * sig
        for i in range(1, n):                                          # most small pieces start on the skin of a larger one: loose heaps
            if g.random() < grow:
                j = int(g.integers(0, max(1, min(i, int(i * .5) + 1)))); d = g.normal(0, 1, 3); d /= np.linalg.norm(d); P[i, :3] = P[j, :3] + d * (r[i] + r[j]) * CONTACT; P[i, 2] = np.clip(P[i, 2], -2.2 * sig, 2.2 * sig)
        for k in range(steps):
            P[:, :2] %= L; zm = np.abs(P[:, 2]).max() + b + .1; nz = int(np.ceil(2 * zm / cs)); st, it = cells(P, L, cs, nz, -zm, 1.); s.worst = relax(P, L, st, it, cs, nz, -zm, 6, .004 if k < steps * .7 else 0., CONTACT)
        P[:, :2] %= L; zm = np.abs(P[:, 2]).max() + b + .1; nz = int(np.ceil(2 * zm / cs)); st, it = cells(P, L, cs, nz, -zm, 1.); trim(P, L, st, it, cs, nz, CONTACT); P = P[P[:, 3] > a * .4]
        s.z0 = -float((np.abs(P[:, 2]) + P[:, 3]).max()) - .01; s.nz = int(np.ceil(-2 * s.z0 / cs)); s.st, s.it = cells(P, L, cs, s.nz, s.z0, 1.)
        # rank: pieces leave in clumps, not one by one; the share of cross-section with rank below x is x
        c = np.array([vn3(p[0] / L * 9, p[1] / L * 9, p[2] / 4., 5, 1) for p in P]) + g.normal(0, .22, len(P)); o = np.argsort(c); A = np.pi * P[o, 3]**2; cu = np.cumsum(A) - .5 * A; s.rank = np.empty(len(P)); s.rank[o] = cu / A.sum(); s.tau = A.sum() / L**2; s.P = P
        np.savez(fn, P=P, rank=s.rank, st=s.st, it=s.it, nz=s.nz, z0=s.z0, worst=s.worst); 
    @property
    def full(s): return float((np.pi * s.P[:, 3]**2).sum() / s.L**2)
    @property
    def pack(s): return (float(s.L), float(s.cs), int(round(s.L / s.cs)), int(s.nz), float(s.z0), s.st, s.it, s.P, s.rank, s.full)
if __name__ == '__main__':
    import time
    for n, a in dict(A=(1, 64., .16, 5., 2.9, 2.2, 3.4, 1.), B=(2, 64., .16, 3., 2.9, 4.2, 4.2, 1.), C=(3, 64., .12, 4., 3.1, .5, 2.2, 1.), fine=(4, 8., .01, .12, 3.1, .15, 1.3, .125)).items():
        t = time.time(); T = Tile(*a); z = np.abs(T.P[:, 2]); print(n, len(T.P), 'pieces, depth', round(T.full, 3), 'worst left before trim', round(T.worst, 3), 'z90', round(np.percentile(z, 90), 2), 'zmax', round(z.max(), 2), 'fill', round((4.19 * T.P[:, 3]**3).sum() / T.L**2 / (2 * np.percentile(z, 90)), 3), 'list', len(T.it), f'{time.time() - t:.0f} s')
