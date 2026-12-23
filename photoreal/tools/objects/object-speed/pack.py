"""Turns what inputs.py kept into the small files the shared march reads: python pack.py disc|hole|lit|flow|jet|shell. Output: data/.

disc  record (json), colour table and temperature table      flow  the looping maps, whole (.cache) and at half size (data)
jet   sparse bricks of a dense volume, three levels           shell  a direction map with its coarser levels, light kept
"""
import base64, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(HERE, '.cache/in/'); O = os.path.join(HERE, 'data/'); FULL = 0x80000000
os.makedirs(O, exist_ok=True)
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def disc(kind):
    r = json.load(open(I + kind + '.json')); z = np.load(I + kind + '.npz'); n = 1024; lt = np.linspace(2.7, 10.5, n); old = np.linspace(*r['lt'], len(z['tab']))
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


def bricks(v, levels=3, across=(20, 20), eps=2e-3):
    """v [z][y][x][7]: light of three lines, scattered r g b, opacity, each per cell. A brick is dropped when a ray through the whole volume of such
    bricks could not change the picture by `eps` of its bright level."""
    pages, scales, index, first, x0 = [], [], [], [], 0; col = v[..., :6].max(-1); bright = np.percentile(col.sum(1)[col.sum(1) > 0], 99.); n = v.shape[2] / 2; lo_j, lo_a = eps * bright / n, eps / n; grid0 = None; occupied = []
    for l in range(levels):
        u = v if l == 0 else halve(u); size = 2.**l; nz, ny, nx, _ = u.shape; g = [(k + 7) // 8 for k in (nz, ny, nx)]; p = np.pad(u, [(1, 8 * a - k + 1) for a, k in zip(g, (nz, ny, nx))] + [(0, 0)]); idx = np.zeros(g, np.uint32)
        for k in np.ndindex(*g):
            b = p[k[0] * 8:k[0] * 8 + 10, k[1] * 8:k[1] * 8 + 10, k[2] * 8:k[2] * 8 + 10]; line = b[..., :3].max(); sc = b[..., 3:6].max(); a = b[..., 6].max()
            if max(line, sc) < lo_j and a < lo_a: continue
            two = sc >= lo_j; idx[k] = FULL | (0x1000000 if two else 0) | len(pages)
            for part in ([b[..., [0, 1, 2, 6]]] + ([np.concatenate([b[..., 3:6], b[..., :1] * 0], -1)] if two else [])):
                m = np.maximum(part.max((0, 1, 2)), 1e-20); pages.append(np.round(255 * np.sqrt(part / m)).astype(np.uint8)); scales += [m, m * 0]
        full = idx >= FULL; occupied.append(float(full.mean())); idx = np.where(full, idx, chebyshev(full).astype(np.uint32)); index.append(idx); first.append([x0, 0, 0]); x0 += g[2]; grid0 = grid0 or g
    n = len(pages); ax, ay = across; az = (n + ax * ay - 1) // (ax * ay); at = np.zeros((az * 10, ay * 10, ax * 10, 4), np.uint8)
    for i, b in enumerate(pages): x, y, z = i % ax * 10, i // ax % ay * 10, i // (ax * ay) * 10; at[z:z + 10, y:y + 10, x:x + 10] = b
    ix = np.full((grid0[0], grid0[1], x0), 1, np.uint32)
    for i, f in zip(index, first): ix[:i.shape[0], :i.shape[1], f[0]:f[0] + i.shape[2]] = i
    return dict(cells=[v.shape[2], v.shape[1], v.shape[0]], levels=levels, first=first, bricks=n, occupied=occupied, atlas=[ax * 10, ay * 10, az * 10], index=[x0, grid0[1], grid0[0]]), at, ix, np.array(scales, np.float32)


def jet():
    v = np.load(I + 'jet.npy').astype(np.float32); h, at, ix, sc = bricks(v); at.tofile(O + 'jet-atlas.bin'); ix.astype('<u4').tofile(O + 'jet-index.bin'); sc.astype('<f4').tofile(O + 'jet-scale.bin')
    s = v.sum((0, 1, 2), dtype=np.float64); w = v[..., :6].sum(-1); g = [(np.arange(k) + .5 - k / 2) for k in v.shape[:3]]; h.update(total=[float(x) for x in s], spread=[float((w.sum(tuple(a for a in range(3) if a != k)) * g[k]**2).sum() / w.sum()) for k in (2, 1, 0)]); json.dump(h, open(O + 'jet.json', 'w')); print(h, 'dense MB', v.size * 2 / 1e6, 'atlas MB', at.nbytes / 1e6)


def shell(ks=(0, 1, 2, 3)):
    out = []
    for k in ks:
        j = json.load(open(I + 'shell%d.json' % k)); a = np.frombuffer(base64.b64decode(j['map']), np.float16).reshape(j['n'] + 8, j['width'], 4); a.tofile(O + 'shell%d.bin' % k); out.append(dict(n=j['n'], width=j['width'], height=j['n'] + 8, mean=j['st'][0], least=j['st'][1], most=j['st'][2], light=j['light'][:2], file='shell%d.bin' % k))
    json.dump(out, open(O + 'shell.json', 'w'))


if __name__ == '__main__':
    for a in sys.argv[1:]: disc(a) if a in ('disc', 'hole', 'lit') else globals()[a]()
