"""python clips.py bloom|fly OUT.mp4 frames [width] [first,step]: frames go to a folder beside the film so that a stopped run can go on; the film is made when all are there."""
import sys, subprocess, time; from arc import *; from sheet_star import label, STAR26
from PIL import Image; from scene_arc import star_disc, globe, stars, setup
what, out, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); w = int(sys.argv[4]) if len(sys.argv) > 4 else 1280; h = w * 9 // 16; a, b = map(int, sys.argv[5].split(',')) if len(sys.argv) > 5 else (0, 1); fd = out + '.frames'; os.makedirs(fd, exist_ok=True); T = time.time()
def save(i, im, text): D.save(f'{fd}/{i:04d}.png', im); p = Image.open(f'{fd}/{i:04d}.png'); label(p, (w // 60, w // 70), text, w // 64); p.save(f'{fd}/{i:04d}.png')
ease = lambda x: x * x * (3 - 2 * x)
if what == 'bloom':
    # The pattern is worked out at a few keys and blended between them; only the cover changes every frame, and that is one comparison a sample.
    ss = 2; L = sun(); cam = Camera(unit(np.array([1, .2, .30])) * 9, fov=26, w=w, h=h, ss=ss); ph = L.photosphere(cam)[..., :3]; u = np.arange(N) / (N - 1); ys = np.interp(u, [0, .06, .62, .74, 1], [33.6, 34.6, 42.2, 53.0, 56.4]); rs = records(years=[f'{y:.3f}' for y in ys]); K = 13
    y, x = np.mgrid[:h * ss, :w * ss]; d = unit(cam.f + ((x + .5 - w * ss / 2) * cam.pix / ss)[..., None] * cam.r - ((y + .5 - h * ss / 2) * cam.pix / ss)[..., None] * cam.u).reshape(-1, 3); bb = d @ cam.eye; hits = []
    for R in (1.004, 1.010): q = bb * bb - (cam.eye @ cam.eye - R * R); on = np.flatnonzero(q > 0); n = unit(cam.eye + d[on] * (-bb[on] - np.sqrt(q[on]))[:, None]); hits.append((on, n, np.maximum(np.abs(np.sum(n * d[on], 1)), .16)))
    sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); rot = lambda t: float(sm(.72, .86, t)); pts = ball(16000); keys = {}
    def key(k):
        if k not in keys: t = k / (K - 1); m = [Mat(L, 0., days=34. * t + e, rot=rot(t)) for e in (0., 1.3)]; keys[k] = [m[0].field(pts, .02)] + [q.field(p[1], .004) for q, p in zip(m, hits)]; [keys.pop(j) for j in list(keys) if j < k - 1]
        return keys[k]
    for i in range(a, N, b):
        if os.path.exists(f'{fd}/{i:04d}.png'): continue
        r = rs[i]; t = u[i] * (K - 1); k = min(int(t), K - 2); g = t - k; A_, B_ = key(k), key(k + 1); f = [(1 - g) * p + g * q for p, q in zip(A_, B_)]; soft = .42 - .12 * rot(u[i]); m = Mat(L, 0., soft=soft); c = r['cover']; lo, hi = f[0].min() - 3, f[0].max() + 1
        for _ in range(30): z = (lo + hi) / 2; lo, hi = (z, hi) if np.mean(1 - np.exp(-m.depth(f[0], z))) > c else (lo, z)
        tau = np.zeros(len(d))
        for e, (on, n, mu) in enumerate(hits): tau[on] += m.depth(f[1 + e], z + (.22 * soft if e else 0)) * (.4 if e else .6) / mu
        v = np.exp(-tau).reshape(h, ss, w, ss).mean((1, 3))[..., None]; save(i, D.develop(ph * v, 1.75, L.white.max(), cam.deg, 1.), f"year {ys[i]:.1f}   {r['stage']}   {c * 100:.1f} % of the light held back   visible light, one exposure\nstretched time: the pattern itself drifts for 34 days only"); print(i, time.time() - T, flush=True)
if what == 'fly':
    L, r, A = setup(n=1500); P = A.now; W = A.sets[0][0]; mean = np.median(W, 0); k = np.linspace(0, 1, 520); sw = -unit(P); across = unit(np.cross([0, 0, 1.], P)); f = np.where(k < .5, .5 * (2 * k)**3, 1 - .5 * (2 - 2 * k)**3); d0 = np.linalg.norm(P); ph = None
    def path(s):
        """Camera: starts a few radii off the pole, rides beside the outbound stream, ends short of the planet and past its limb."""
        g = np.interp(s, [0, .12, .5, .88, 1], [.02, .06, .5, .972, .9985]); q = np.array([np.interp(g, f, mean[:, c]) for c in range(3)]); wide = 1.1 * A.wide * (4 * g * (1 - g))**.85 + .02; far = np.interp(s, [0, .10, .5, .9, 1], [5.2, 3.4, 7.5, 1.2, .10]); return q + (across * .55 + np.array([0, 0, .8])) * far, q
    S = [float(np.interp(i / (N - 1), [0, .30, .42, .66, 1], [0, .11, .22, .80, 1])) for i in range(N)]; ker = np.hanning(25); ker /= ker.sum(); S = np.clip(np.convolve(np.pad(S, 12, 'reflect', reflect_type='odd'), ker, 'valid'), 0, 1)
    for i in range(a, N, b):
        if os.path.exists(f'{fd}/{i:04d}.png'): continue
        s = S[i]; e, q = path(s); d0_ = unit(np.array([0, 0, .5]) - e); d1_ = unit(P - e); m = float(ease(np.clip((i / (N - 1) - .03) / .40, 0, 1))); an = np.arccos(np.clip(d0_ @ d1_, -1, 1)); look = e + (np.sin((1 - m) * an) * d0_ + np.sin(m * an) * d1_) / np.sin(an); cam = Camera(e, target=look, fov=44, w=w, h=h, ss=1); g = A.draw(cam); gl, on = globe(cam, P, A.Rp, sw); g[on & (np.linalg.norm(P - e) < d0)] *= .0; o = heat(L, cam, np.full((h, w), 1 - r['cover'])); x = g[..., 0] / STAR26; ev = .55 / max(np.quantile(x[~on], .985) if (~on).any() else 1, .25); hot = np.where(on, gl, o); im = D.film(D.glare((hot[..., None] / STAR26 * .35 + stars(cam)[..., None]) * HEAT + x[..., None] * ev * LINE, cam.deg, .8)); save(i, im, f'FALSE COLOUR, 25.75-26.25 µm   amber: heat   blue: drive line, exposed {ev:.1e} of the heat   {np.linalg.norm(e) * 6.957e8 / 1.496e11:.3f} au from the star'); print(i, time.time() - T, flush=True)
if len(os.listdir(fd)) >= N: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', fd + '/%04d.png', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
