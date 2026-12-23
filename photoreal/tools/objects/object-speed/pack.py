"""Turns what inputs.py kept into the small files the shared march reads: python pack.py disc|hole|lit|flow|jet|shell. Output: data/.

disc  record (json), colour table and temperature table      flow  the looping maps, whole (.cache) and at half size (data)
jet   sparse bricks of a dense volume, three levels           shell  a direction map with its coarser levels, light kept
"""
import base64, gzip, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(HERE, '.cache/in/'); O = os.path.join(HERE, 'data/'); FULL = 0x80000000
os.makedirs(O, exist_ok=True)
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def disc(kind):
    r = json.load(open(I + kind + '.json')); r.update(dict(hole=dict(high=140 * r['P']['M'] / r['P']['rd'])).get(kind, {})); z = np.load(I + kind + '.npz'); n = 1024; lt = np.linspace(2.7, 10.5, n); old = np.linspace(*r['lt'], len(z['tab']))
    r['colour'] = b64(np.stack([np.interp(lt, old, z['tab'][:, c]) for c in range(3)], 1).astype(np.float32) - np.float32(np.log(r['white'])))   # ln of light over white
    r['temperature'] = b64(np.log(z['Tr']).astype(np.float32)); r.pop('lt'); json.dump(r, open(O + kind + '.json', 'w'))


def flow():
    m = np.load(I + 'flow.npy'); nf, nu, npp, _ = m.shape; m.tofile(I + 'flow.bin')
    a = m.astype(np.float32); a = a[:, ::2] * .5 + a[:, 1::2] * .5; a = np.roll(a, 0, 2); a = .5 * (a[:, :, ::2] + a[:, :, 1::2])
    # Texel k of the small map is the mean of 2k and 2k + 1, whose middle is half an old texel on: the reader adds that. Every second frame is kept.
    a = a[::2]; s = a - a.mean((2,), keepdims=True); g = 28. / s.std((0, 2), keepdims=True); np.clip(np.round(112 + s * g), 0, 255).astype(np.uint8).tofile(O + 'flow.bin'); json.dump(dict(frames=nf // 2, rows=nu // 2, cols=npp // 2, full=[nf, nu, npp]), open(O + 'flow.json', 'w'))


def halve(v): n = [k // 2 for k in v.shape[:3]]; return v[:2 * n[0], :2 * n[1], :2 * n[2]].reshape(n[0], 2, n[1], 2, n[2], 2, -1).mean((1, 3, 5))


def chebyshev(full):
    """Bricks to the nearest full one, along the largest axis; 0 never occurs in an empty brick."""
    d = np.where(full, 0, 255); 
    for k in range(1, 256):
        near = d == k - 1
        if not near.any(): break
        for ax in range(3): p = np.pad(near, [(1, 1) if a == ax else (0, 0) for a in range(3)]); near = near | np.take(p, range(0, near.shape[ax]), ax) | np.take(p, range(2, near.shape[ax] + 2), ax)
        d = np.where((d == 255) & near, k, d)
    return d


def up(a):
    """Twice finer, linear between cell centres."""
    for ax in range(3):
        n = a.shape[ax]; p = np.pad(a, [(1, 1) if k == ax else (0, 0) for k in range(a.ndim)], 'edge'); t = lambda o: np.take(p, np.arange(n) + 1 + o, ax); o = np.empty(a.shape[:ax] + (2 * n,) + a.shape[ax + 1:], np.float32); i = [slice(None)] * a.ndim
        i[ax] = slice(0, None, 2); o[tuple(i)] = .75 * t(0) + .25 * t(-1); i[ax] = slice(1, None, 2); o[tuple(i)] = .75 * t(0) + .25 * t(1); a = o
    return a


def per_brick(e, f): g = [k // 8 for k in e.shape]; return f(e.reshape(g[0], 8, g[1], 8, g[2], 8), (1, 3, 5))


def bricks(v, levels=5, tables=5, across=(20, 20), light=.03, dust=.015):
    """v [z][y][x][7]: light of three lines, scattered r g b, opacity, each per cell. Every place is kept at the coarsest level whose error along
    a ray through one brick stays under `light` of the picture's bright level and `dust` of optical depth. Table l serves pictures whose pixels are 2^l cells wide."""
    q = 8 << (levels - 1); v = np.pad(v, [((-k % q) // 2, (-k % q + 1) // 2) for k in v.shape[:3]] + [(0, 0)]); col = v[..., :6].sum(1).max(-1); bright = np.percentile(col[col > 0], 99.); P = [v]
    for _ in range(levels - 1): P.append(halve(P[-1]).astype(np.float32))
    # At the finest level scattered light is kept times the square of the distance to the star, which the march divides out again: a smooth field, with no
    # speckle beside the star. Coarser levels hold the light itself, since only plain means keep the sum.
    far2 = lambda L, l: (sum(np.meshgrid(*[((np.arange(k) + .5) * 2.**L - n / 2)**2 for k, n in zip(P[L].shape[:3], v.shape[:3])], indexing='ij', sparse=True)) + 2.25).astype(np.float32)[..., None] if l == 0 else 1.
    U = [np.concatenate([p[..., :3], p[..., 3:6] * far2(l, l), p[..., 6:]], -1) for l, p in enumerate(P)]
    pages, scales, index, first, x0, home, share, rng = [], [], [], [], 0, {}, [], np.random.default_rng(1)
    def page(l, k):
        """Brick k of level l, stored once however many tables use it."""
        if (l, k) in home: return home[l, k]
        u = U[l]; i = [np.clip(np.arange(8 * a - 1, 8 * a + 9), 0, n - 1) for a, n in zip(k, u.shape)]; b = u[np.ix_(*i)]; two = P[l][tuple(slice(8 * a, 8 * a + 8) for a in k)][..., 3:6].max() * 8 * 2**l > .03 * light * bright; home[l, k] = FULL | (0x1000000 if two else 0) | len(pages) | l << 26
        # Bytes are shares of the brick's largest value, rounded up or down by chance so that the mean of faint gas beside a knot is kept.
        # (Square roots kept more steps but lost 8 % of the light: linear reads between them fall short.)
        for part in ([b[..., [0, 1, 2, 6]]] + ([np.concatenate([b[..., 3:6], b[..., :1] * 0], -1)] if two else [])): m = np.maximum(part.max((0, 1, 2)), 1e-20); pages.append(np.floor(np.minimum(255 * part / m + rng.random(part.shape), 255)).astype(np.uint8)); scales.extend([m, m * 0])
        return home[l, k]
    for L in range(tables):
        u = U[L]; size = 2.**L; g = tuple(k // 8 for k in u.shape[:3]); idx = np.zeros(g, np.uint32); lev = np.full(g, L); w = u
        for l in range(L + 1, levels):
            w = U[l]
            for _ in range(l - L): w = up(w)
            e = np.abs(np.concatenate([w[..., :3], w[..., 3:6] / far2(L, l), w[..., 6:]], -1) - P[L]); ej = e[..., :6].max(-1); ea = e[..., 6]; ok = (per_brick(ej, np.mean) * 8 * size < light * bright) & (per_brick(ej, np.max) * 2 * size < light * bright) & (per_brick(ea, np.mean) * 8 * size < dust) & (per_brick(ea, np.max) * 2 * size < 2 * dust)
            f = 1 << (l - L); ok = np.repeat(np.repeat(np.repeat(ok.reshape(g[0] // f, f, g[1] // f, f, g[2] // f, f).all((1, 3, 5)), f, 0), f, 1), f, 2); lev = np.where(ok & (lev == l - 1), l, lev)
        void = (per_brick(P[L][..., :6].max(-1), np.max) * 8 * size < 1e-4 * bright) & (per_brick(u[..., 6], np.max) * 8 * size < 1e-4)
        for k in np.ndindex(*g):
            if not void[k]: l = lev[k]; idx[k] = page(l, tuple(a >> (l - L) for a in k))
        idx = np.where(void, chebyshev(~void).astype(np.uint32), idx); index.append(idx); first.append([x0, 0, 0]); x0 += g[2]; share.append([float(((lev == l) & ~void).mean()) for l in range(levels)] + [float(void.mean())])
    n = len(pages); ax, ay = across; az = (n + ax * ay - 1) // (ax * ay); at = np.zeros((az * 10, ay * 10, ax * 10, 4), np.uint8)
    for i, b in enumerate(pages): x, y, z = i % ax * 10, i // ax % ay * 10, i // (ax * ay) * 10; at[z:z + 10, y:y + 10, x:x + 10] = b
    g = index[0].shape; ix = np.full((g[0], g[1], x0), 1, np.uint32)
    for i, f in zip(index, first): ix[:i.shape[0], :i.shape[1], f[0]:f[0] + i.shape[2]] = i
    return dict(cells=[v.shape[2], v.shape[1], v.shape[0]], levels=tables, first=first, bricks=n, share=share, atlas=[ax * 10, ay * 10, az * 10], index=[x0, g[1], g[0]]), at, ix, np.array(scales, np.float32)


def core(v, r0=4.):
    """Takes the peak of scattered light round the star out of the cells: it is a point to any step of the march, so it goes in the record as a small Gaussian."""
    ax = [np.arange(k) + .5 - k / 2 for k in v.shape[:3]]; r2 = sum(np.meshgrid(*[a * a for a in ax], indexing='ij', sparse=True)); ring = (r2 > r0**2) & (r2 < (r0 + 1)**2); cap = np.array([np.percentile(v[..., c][ring], 75) for c in (3, 4, 5)], np.float32)
    s = v[..., 3:6]; over = np.maximum(s - cap, 0) * (r2 < r0**2)[..., None]; v = v.copy(); v[..., 3:6] = s - over; e = over.astype(np.float64); return v, e.sum((0, 1, 2)).tolist(), float(np.sqrt((e.sum(-1) * r2).sum() / e.sum() / 3))


def jet():
    whole = np.load(I + 'jet.npy').astype(np.float32); v, peak, wide = core(whole); h, at, ix, sc = bricks(v); open(O + 'jet-atlas.gz', 'wb').write(gzip.compress(at.tobytes(), 9, mtime=0)); ix.astype('<u4').tofile(O + 'jet-index.bin'); sc.astype('<f4').tofile(O + 'jet-scale.bin')
    v = whole; h.update(core=peak, core_radius=wide); s = v.astype(np.float64).sum((0, 1, 2)); w = v[..., :6].sum(-1); g = [(np.arange(k) + .5 - k / 2) for k in v.shape[:3]]; h.update(total=[float(x) for x in s], spread=[float((w.sum(tuple(a for a in range(3) if a != k)) * g[k]**2).sum() / w.sum()) for k in (2, 1, 0)]); json.dump(h, open(O + 'jet.json', 'w')); print(h, 'dense MB', v.size * 2 / 1e6, 'atlas MB', at.nbytes / 1e6)


def shell(ks=(0, 1, 2, 3)):
    out = []
    for k in ks:
        j = json.load(open(I + 'shell%d.json' % k)); a = np.frombuffer(base64.b64decode(j['map']), np.float16).reshape(j['n'] + 8, j['width'], 4); a.tofile(O + 'shell%d.bin' % k); out.append(dict(n=j['n'], width=j['width'], height=j['n'] + 8, mean=j['st'][0], least=j['st'][1], most=j['st'][2], light=j['light'][:2], file='shell%d.bin' % k))
    json.dump(out, open(O + 'shell.json', 'w'))


if __name__ == '__main__':
    for a in sys.argv[1:]: disc(a) if a in ('disc', 'hole', 'lit') else globals()[a]()
