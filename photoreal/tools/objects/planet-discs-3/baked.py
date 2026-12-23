"""What a graphics card would do, run on the processor and counted: the whole system baked once into two small star-centred textures, then one
short march. Curves of error against cost. python baked.py -> out/cost.json, out/cost.png.
Texture A (per cell): log density of the mixed dust, log column to the star. Texture B (coarse): light scattered many times, one lobe.
A sample is two reads and about 120 operations; nothing else is evaluated while marching (no noise, no map, no shadow ray)."""
import json, sys, time
from look import *
import scenes


@njit(cache=True, parallel=True, fastmath=True)
def bake(G, nr, nt, nf):
    """Average the reference grid down to nr x nt x nf; density as log of the mean, column as log of the mean light let through (tau at 0.55 um scaled)."""
    a, b, c = G.shape[0] // nr, G.shape[1] // nt, G.shape[2] // nf; A = np.zeros((nr, nt, nf, 4), np.float32)
    for i in prange(nr):
        for j in range(nt):
            for k in range(nf):
                s = m = n0 = n1 = 0.0
                for x in range(a):
                    for y in range(b):
                        for z in range(c): g = G[i*a+x, j*b+y, k*c+z]; s += g[0]; m += g[1]; n0 += math.log(g[2] + 1e-12); n1 += math.log(g[3] + 1e-12)
                q = 1.0 / (a * b * c); A[i, j, k, 0] = math.log(s * q + 1e-14); A[i, j, k, 1] = math.log(m * q + 1e-14); A[i, j, k, 2] = n0 * q; A[i, j, k, 3] = n1 * q
    return A


@njit(cache=True, parallel=True, fastmath=True)
def short(A, r0, dl, J, jdl, opt, star, pos, fwd, right, up, fov, w, h, n, hr, zmax, rin, rout, mode, seed):
    """n samples a ray inside a flared shell |z| < zmax H(r). mode 0: even steps; 1: steps matched to the flared height and thinning with distance from the star; 2: 1 plus one fix of the first opaque step."""
    out = np.zeros((h, w, 3), np.float32); used = np.zeros(h)
    for jy in prange(h):
        np.random.seed(seed + jy); g = np.empty(4); js = np.empty(12); T = np.empty(3); c = np.empty(3); O = opt
        for ix in range(w):
            u = (ix + .5 - w / 2) / w * 2 * fov; v = -(jy + .5 - h / 2) / w * 2 * fov; dx, dy, dz = fwd[0] + u*right[0] + v*up[0], fwd[1] + u*right[1] + v*up[1], fwd[2] + u*right[2] + v*up[2]; q = 1 / math.sqrt(dx*dx + dy*dy + dz*dz); dx *= q; dy *= q; dz *= q
            b = pos[0]*dx + pos[1]*dy + pos[2]*dz; d = b*b - (pos[0]**2 + pos[1]**2 + pos[2]**2 - rout * rout)
            if d <= 0: continue
            t = max(-b - math.sqrt(d), 0.0); end = -b + math.sqrt(d); T[:] = 1; c[:] = 0; ns = 0; jit = np.random.random(); L = (end - t) / n; first = True; back = False; prev = 0.0
            while t < end and ns < 4 * n:
                x, y, z = pos[0] + t*dx, pos[1] + t*dy, pos[2] + t*dz; r = math.sqrt(x*x + y*y + z*z) + 1e-6; R = math.sqrt(x*x + y*y) + 1e-6; top = zmax * hr * R * (R / 100)**0.22 + 0.02 * rin
                if mode == 0: ds = L
                else:
                    if abs(z) > top:                                                     # jump to the shell: no read, only arithmetic
                        rate = abs(dz) + zmax * hr * 1.25 * (abs(x*dx + y*dy) / R) + 1e-4; t += max((abs(z) - top) / rate, 0.002 * r); continue
                    ds = 40.0 / n * max(0.40 * hr * R * (R / 100)**0.22 / max(abs(dz), 0.30), 0.03 * r)
                    if back: ds *= 0.25
                if first: t += ds * jit; first = False; continue
                tm = t + 0.5 * ds if mode else t; t += ds; ns += 1; x, y, z = pos[0] + tm*dx, pos[1] + tm*dy, pos[2] + tm*dz; r = math.sqrt(x*x + y*y + z*z) + 1e-6
                if r < r0: continue
                R = math.sqrt(x*x + y*y) + 1e-9; lat = math.asin(max(min(z / r, 1.0), -1.0)); phi = math.atan2(y, x)
                if phi < 0: phi += 6.283185307179586
                read(A, r0, dl, r, lat, phi, g, 4); a = math.exp(g[0]); m = math.exp(g[1]); n0 = math.exp(g[2]); n1 = math.exp(g[3]); kg = (a * (O[1, 0, 0] + O[1, 0, 1]) + m * (O[1, 1, 0] + O[1, 1, 1])) * ds
                if mode == 2 and not back and kg > 0.7 and T[1] > 0.3: t -= ds; back = True; continue                     # one step back, then quarter steps through the surface
                if kg < 1e-6: continue
                read(J, r0, jdl, r, lat, phi, js, 12); mu = -(x*dx + y*dy + z*dz) / r; et = -((x*dx + y*dy) * z / (R * r) - R / r * dz); ef = -(x*dy - y*dx) / R
                for q_ in range(3):
                    ks, km = a * O[q_, 0, 1], m * O[q_, 1, 1]; kt = ks + km + a * O[q_, 0, 0] + m * O[q_, 1, 0]; l = star[q_] / (r * r) * math.exp(-min(n0 * (O[q_, 0, 0] + O[q_, 0, 1]) + n1 * (O[q_, 1, 0] + O[q_, 1, 1]), 80.0)); em = l * 12.566371 * (ks * hg(mu, O[q_, 0, 2]) + km * hg(mu, O[q_, 1, 2]))
                    f = math.sqrt(js[4*q_+1]**2 + js[4*q_+2]**2 + js[4*q_+3]**2) + 1e-30; an = min(f, .95); ca = (mu * js[4*q_+1] + et * js[4*q_+2] + ef * js[4*q_+3]) / f; em += star[q_] * math.exp(js[4*q_]) * 157.91367 * (ks * hg(ca, O[q_, 0, 2] * an) + km * hg(ca, O[q_, 1, 2] * an))
                    w1 = -math.expm1(-kt * ds); c[q_] += T[q_] * em * w1 / kt; T[q_] *= 1 - w1
                if T[1] < 0.02: break
            used[jy] += ns
            for q_ in range(3): out[jy, ix, q_] = c[q_]
    return out, used.sum() / (w * h)


def run(w=480):
    from scipy.ndimage import gaussian_filter as gf
    s = scenes.make('main', shape=(576, 144, 512), octaves=4); h = w * 5 // 8; res = dict(steps=[], grid=[], table=[]); opt = np.array([optics(u) for u in EYE]); star_ = s.star_spec(EYE); J = s.many(EYE); hr = s.base['h100'] / 100; ref = {}; cams = {i: Camera.orbit(20000, i, 20, 330, w=w, h=h) for i in (20, 60, 86)}
    grids = {}
    def shot(A, i, n, mode, J=J, jd=None, k=1):
        c = cams[i]; dl = math.log(2500 / s.r0) / A.shape[0]; o = 0
        for q in range(k): a, u = short(A, s.r0, dl, J, jd or s.dl * s.fr, opt, star_, c.pos, c.f, c.r, c.u, c.t, w, h, n, hr, 5.2, .1, 320., mode, 1 + q * 999); o = o + a / k
        return o, u
    def err(a, i):                                                                         # relative, with a floor at 2 % of the bright disc: near-black sky must not count
        r = V.lum(gf(ref[i], (.7, .7, 0))); e = np.abs(V.lum(gf(a, (.7, .7, 0))) - r) / np.maximum(r, 0.02 * np.percentile(r, 99)); return 100 * float(np.sqrt((e**2).mean())), 100 * float(np.percentile(e, 95))
    A0 = bake(s.G, 576, 144, 512)
    for i in cams: ref[i] = shot(A0, i, 640, 1, k=2)[0]
    for mode in (0, 1, 2):
        for n in (12, 20, 32, 48, 80, 160):
            for i in cams: a, u = shot(A0, i, n, mode); res['steps'].append((mode, n, i, u, *err(a, i)))
    for g in ((288, 144, 512), (288, 72, 256), (192, 72, 256), (192, 48, 128), (96, 48, 128), (96, 36, 64)):
        A = bake(s.G, *g)
        for i in cams: a, u = shot(A, i, 320, 1); res['grid'].append((g, np.prod(g) * 8 / 2**20, i, *err(a, i)))
    for f in ((1, 1, 1), (2, 2, 2), (4, 4, 4), 'none'):
        if f == 'none': J2 = J.copy(); J2[..., 0::4] = -60; jd = None
        else: a, b, c = f; J2 = J[:J.shape[0] // a * a, :J.shape[1] // b * b, :J.shape[2] // c * c]; J2 = np.ascontiguousarray(J2.reshape(J2.shape[0] // a, a, J2.shape[1] // b, b, J2.shape[2] // c, c, 12).mean((1, 3, 5))).astype('f4'); jd = s.dl * s.fr * a
        for i in cams: a, u = shot(A0, i, 320, 1, J=J2, jd=jd); res['table'].append((str(J2.shape[:3]) if f != 'none' else 'none', i, *err(a, i)))
    json.dump(res, open('out/cost.json', 'w'), default=float)
    for k, v in res.items():
        print(k)
        for r in v: print('  ', *[f'{q:.2f}' if isinstance(q, float) else q for q in r])


def plot():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    d = json.load(open('out/cost.json')); f, ax = plt.subplots(1, 2, figsize=(12, 4.6), constrained_layout=True); col = ('#8a8a8a', '#2a78d6', '#c2571a'); nm = ('even steps', 'steps matched to the layer', 'the same, stepping back at the surface')
    for m in range(3):
        for j, i in enumerate((20, 60, 86)): r = [x for x in d['steps'] if x[0] == m and x[2] == i]; ax[0].plot([x[3] for x in r], [x[4] for x in r], ['-', '--', ':'][j], marker='o', ms=4, color=col[m], label=nm[m] if j == 0 else None)
    ax[0].set(xscale='log', yscale='log', xlabel='texture samples a pixel (measured mean)', ylabel='error, % rms', title='March: solid 20, dashed 60, dotted 86 degrees'); ax[0].legend(frameon=False, fontsize=9)
    for j, i in enumerate((20, 60, 86)): r = [x for x in d['grid'] if x[2] == i]; ax[1].plot([x[1] for x in r], [x[3] for x in r], ['-', '--', ':'][j], marker='o', ms=4, color=col[1], label=f'{i} degrees')
    ax[1].set(xscale='log', yscale='log', xlabel='baked texture, MB', ylabel='error, % rms', title='Size of the baked texture'); ax[1].legend(frameon=False, fontsize=9)
    for a in ax: a.grid(alpha=.25); a.spines[['top', 'right']].set_visible(False)
    f.savefig('out/cost.png', dpi=140)


if __name__ == '__main__': run(int(sys.argv[1]) if len(sys.argv) > 1 else 480); plot()
