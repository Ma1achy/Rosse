"""heat.py OUTDIR NAME AIR SKIN OUT.png [fins]: a posed cast in the thermal infrared at 10 micrometres, from the same bodies the tracer drew. White is warm; nothing painted: warmth from laws, light from Planck.
AIR: C; SKIN: how much warmer than the air the skin is on the mean (elsewhere/laws.py). Legs, tail and snout lose more than they get: skin falls towards the air with distance from the middle of the body (OURS); fins are fed with blood at 38.5 C and cool towards the tip as a cooling fin does (OURS numbers, known law)."""
import math, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
def sheets(p):  # the ANI2 form of ../animals-2/src/write.rs
    b = open(p, 'rb').read(); u = lambda o: struct.unpack_from('<I', b, o)[0]; o = 8 + 12 * u(4); o += 4 + 64 * u(o); k = u(o); o += 4; L = []
    for _ in range(k):
        n, t = u(o), u(o + 4); o += 8; a = lambda o, c, w, d: np.frombuffer(b, d, c * w, o).reshape(c, w)
        P, N = a(o, n, 3, '<f4'), a(o + 12 * n, n, 3, '<f4'); o += 32 * n; C = a(o, n, 4, 'u1'); o += 4 * n; T = a(o, t, 3, '<u4'); o += 12 * t; M = np.frombuffer(b, '<u4', t, o); o += 4 * t; L.append((P, N, T, M))
    h = u(o); assert h == 0; o += 4 + 4 + 4; return L, np.frombuffer(b, '<f4', 12, o).reshape(3, 4)
def planck(T, um=10.): return 1 / (np.exp(14387.8 / um / (np.asarray(T) + 273.15)) - 1)
def many(P, V, T, N, view, w, h, Z, I):  # dots, close enough together that no pixel stays empty
    e, f, s, u, tan = view; q = P - e; z = q @ f; ok = z > .1; z1 = z[ok]; x = ((q[ok] @ s) / z1 / tan + 1) * w / 2; y = h / 2 - (q[ok] @ u) / z1 / tan * w / 2; v = V[ok]
    for dx in (0, 1):
        for dy in (0, 1):
            i, j = (x + dx - .5).astype(int), (y + dy - .5).astype(int); g = (i >= 0) & (i < w) & (j >= 0) & (j < h); k = j[g] * w + i[g]; o = np.argsort(-z1[g]); k, zz, vv = k[o], z1[g][o], v[g][o]; near = zz < Z[k]; Z[k[near]] = zz[near]; I[k[near]] = vv[near]
def split(P, T, V, size):  # large triangles cut until their dots lie closer than `size`
    A = [P]; B = [V]
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; va, vb, vc = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; l = np.maximum(np.linalg.norm(a - b, axis=1), np.maximum(np.linalg.norm(b - c, axis=1), np.linalg.norm(c - a, axis=1))); n = np.clip(np.ceil(l / size).astype(int), 1, 60)
    for k in np.unique(n[n > 1]):
        q = n == k; g = [(i / k, j / k) for i in range(k + 1) for j in range(k + 1 - i)]
        for i, j in g: A.append(a[q] * (1 - i - j) + b[q] * i + c[q] * j); B.append(va[q] * (1 - i - j) + vb[q] * i + vc[q] * j)
    return np.concatenate(A), np.concatenate(B)
def main(d, names, air, skin, out, fins):
    v = {k: [float(x) for x in r.split()] for k, r in (l.split(' ', 1) for l in open(f'{d}/view.txt').read().splitlines() if ' ' in l)}; w, h = map(int, v['size']); e, k = np.array(v['eye']), np.array(v['look']); f = k - e; f /= np.linalg.norm(f); s = np.cross(f, [0, 0, 1]); s /= np.linalg.norm(s); u = np.cross(s, f); tan = math.tan(math.radians(v['fov'][0]) / 2); view = (e, f, s, u, tan); Z = np.full(w * h, 1e9); I = np.full(w * h, np.nan)
    for n in names.split(','):
        L, M = sheets(f'{d}/{n}.ani'); body = L[0][0]; lo, hi = body.min(0), body.max(0); trunk = body[(body[:, 2] > lo[2] + .42 * (hi[2] - lo[2]))]; c = np.median(trunk, 0); size = np.linalg.norm((c @ M[:, :3].T + M[:, 3]) - e) * tan * 2 / w * .8
        for i, (P, N, T, mat) in enumerate(L):
            if i == 0: r = np.linalg.norm((P - c) * [.8, 1, 1], axis=1) / (.30 * (hi[0] - lo[0])); V = air + skin * (.30 + 1.10 * np.exp(-r**2 * .9))
            elif mat[0] == 5: V = np.full(len(P), 35.)
            elif mat[0] in (2, 6) and fins and (P[:, 2].max() - P[:, 2].min()) > .25 and P[:, 2].min() > c[2]: x = (P[:, 2] - P[:, 2].min()) / np.ptp(P[:, 2]); V = air + (38.5 - air) * np.cosh(1.1 * (1 - x)) / math.cosh(1.1)
            elif mat[0] == 7: V = np.full(len(P), air + .22 * skin)  # down keeps the heat in: its outside is almost as cold as the air
            else: V = np.full(len(P), air + .25 * skin)
            q, x = split(P, T, V.astype(float), size); many(q @ M[:, :3].T + M[:, 3], x, None, None, view, w, h, Z, I)
    yy = np.arange(h)[:, None] * np.ones((1, w)); xx = np.ones((h, 1)) * np.arange(w); D = f + ((xx + .5) / w * 2 - 1)[..., None] * tan * s + ((h / 2 - yy - .5) / (w / 2))[..., None] * tan * u; el = np.degrees(np.arcsin(D[..., 2] / np.linalg.norm(D, axis=-1))); back = np.where(el > 0, air - 4 - 22 * np.minimum(1, el / 40)**.6, air + 1.2); I = I.reshape(h, w); T = np.where(np.isnan(I), back, I); lo, hi = air - 6, max(air + skin * 1.4, 38.5 if fins else 0); B = np.clip((planck(T) - planck(lo)) / (planck(hi) - planck(lo)), 0, 1); im = Image.fromarray((B**.9 * 255).astype('u1')).convert('RGB'); d_ = ImageDraw.Draw(im); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', max(12, w // 70))
    for y in range(h // 4, 3 * h // 4): t = hi - (y - h // 4) / (h / 2) * (hi - lo); g = int(np.clip((planck(t) - planck(lo)) / (planck(hi) - planck(lo)), 0, 1)**.9 * 255); d_.line([(w - 34, y), (w - 16, y)], fill=(g,) * 3)
    for t in (lo, (lo + hi) / 2, hi): y = h // 4 + (hi - t) / (hi - lo) * h / 2; d_.text((w - 44, y), f'{t:.0f} C', font=F, fill=(230, 230, 230), anchor='rm')
    im.save(out)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5], 'fins' in sys.argv)
