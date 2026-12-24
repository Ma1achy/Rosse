"""python scene_seeded.py width rays: two seeded worlds and one that was not. Plants are life-core's; this file sets them out and lights them. LIFE_CORE: folder of life-core (branch cloud/alien-lands)."""
import json, sys, time, subprocess
from trace import *; from trace import D; from scenes_cell import note
LC = os.environ.get('LIFE_CORE', '/tmp/wt/alien/photoreal/tools/objects/life-core')
def world_of(seed, line, steps):
    o = os.path.join(OUT, f'seeded-{seed}-{line}'); subprocess.run(['node', os.path.join(HERE, 'seeded.ts'), LC, o, str(seed), str(line), str(steps)], check=True); r = json.load(open(o + '.json')); b = open(o + '.bin', 'rb').read(); g = lambda q, t: np.frombuffer(b, t, q[1], q[0]); return r, [(k, g(k['p'], '<f4').reshape(-1, 3), g(k['c'], '<f4').reshape(-1, 3), g(k['f'], '<u4').reshape(-1, 3), g(k['m'], '<u4')) for k in r['kinds']]
def view(seed, line, steps, w, h, spp, text, soil):
    reset(); r, ks = world_of(seed, line, steps); g = np.random.default_rng(seed); hill = lambda x, y: .16 * fbm(np.stack([x, y, 0 * x], -1).reshape(-1, 3), .22, seed, 4).reshape(np.shape(x)) + .02 * (np.asarray(y) - 3).clip(0) * 1.2; C = []; kinds = []
    for k, p, c, f, m in ks:
        parts = []
        for j in np.unique(m): t = f[m == j]; u, iv = np.unique(t, return_inverse=True); q = r['mats'][j]; ref = np.array(q['refl']); tr = float(np.mean(q['tran']) / max(np.mean(ref), 1e-3)); parts.append((mesh(p[u], iv.reshape(-1, 3), None, np.clip(ref * c[u], 0, .8)), mat(SKIN, R0=q['f0'], rough=q['rough'], vary=0, through=min(tr, 1.))))
        kinds.append((k, parts, np.abs(p[:, :2]).max()))
    n = 420; ax = lambda a, b: a + (b - a) * np.linspace(0, 1, n)**2; y = ax(-1.5, 90.); x = np.linspace(-1, 1, n); X = x[None] * (2.2 + y[:, None] * .62); Y = np.broadcast_to(y[:, None], X.shape); Z = hill(X, Y); P = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange((n - 1) * n).reshape(n - 1, n)[:, :-1].ravel(); T = np.concatenate([np.stack([i, i + 1, i + n], 1), np.stack([i + 1, i + n + 1, i + n], 1)]); tone = np.exp(.28 * fbm(P, 1.1, 5, 4) + .22 * fbm(P, 9., 6, 3)); C.append(put((0, 0, 0), 1, None, mesh(P, T, None, np.array(soil) * tone[:, None]), mat(SKIN, R0=.03, rough=.8, vary=0, bump=.12, bumpk=11)))
    put_at = []
    for k, parts, wide in sorted(kinds, key=lambda q: -q[0]['H']):
        size = k['H']; many = int(np.clip(26 / max(size, .3)**.8, 5, 60)); near = 1.4 + 1.15 * size + 1.2 * wide
        for t in range(many * 12):
            if many <= 0: break
            yy = near + 26 * g.random()**1.7; xx = (g.random() * 2 - 1) * (.6 + yy * .42); rad = .42 * wide
            if any((xx - a)**2 + (yy - b)**2 < (rad + q)**2 for a, b, q in put_at): continue
            put_at.append((xx, yy, rad)); a = g.uniform(0, 6.28); M = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); s = g.uniform(.7, 1.15); many -= 1
            for kk, mm in parts: C.append(put((xx, yy, float(hill(np.array([xx]), np.array([yy]))[0]) - .015 * size), s, M, kk, mm))
    scene(C); glow([]); c = Cam((0, -.9, 1.35), (0, 6, 1.45), 47 * w / h, w, h, lens=.004, focus=4.5); sun = (-.80, .62, .36); W = world(up=(.12, .20, .36), low=(.20, .21, .22), sun=sun, sunrad=.02, sunI=2.4 / (np.pi * .02**2), halo=.032, hg=.72, sig=.0045, alb=(1, 1, 1)); a = draw(c, W, spp, 5)[..., :3]
    return note(D.develop(a, 2.95, 1., c.deg * .5, .5, 1.12, fill=True), None, None, 1, text, 2.4)
if __name__ == '__main__':
    w, spp = int(sys.argv[1]), int(sys.argv[2]); T = time.time(); z = w // 3; h = z * 5 // 4
    a = view(11, 4, 5, z, h, spp, 'SEEDED, 5 landings from the origin\nleft-handed, iron', (.16, .115, .08)); b = view(29, 4, 9, z, h, spp, 'SEEDED by the same line, 9 landings\nleft-handed, iron', (.21, .17, .12)); c = view(53, 7778, 0, z, h, spp, 'NOT SEEDED, life of its own\nright-handed, nickel', (.15, .13, .11)); D.save(OUT + '/seeded.png', np.concatenate([a, b, c], 1)); print(time.time() - T)
