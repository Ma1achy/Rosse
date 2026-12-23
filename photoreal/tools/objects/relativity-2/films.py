"""Clips. python films.py OUT name ...   FRAMES=n STILLS=1 writes n frames as pictures. Every clip can be stopped and started again."""
import json, math, os, subprocess, sys, time
import numpy as np
import hole as H, gas as G, fly as F, camera as C
FPS = 24; NF = int(os.environ.get('FRAMES', 0)); STILLS = bool(os.environ.get('STILLS')); TM = 4.3e6 * 4.9255e-6      # seconds per GM/c3 for the hole in the middle of the Milky Way


WORK, OF = (int(q) for q in os.environ.get('WORK', '0/1').split('/'))      # this process's share of the frames


def _develop(job):
    """One finished frame from its stored light. All pictures of a frame lie in a row, or two by two."""
    from PIL import Image, ImageDraw, ImageFont
    raw, out, keys, i = job; z = np.load(raw + '.npy'); m = json.load(open(raw + '.json')); Z = np.load(raw + '.wide.npy') if m['wide'] else [None] * len(z)
    im = [F.develop(x.astype(float) * k, px, q, m['glare'], None if y is None else y.astype(float) * k) for x, k, px, q, y in zip(z, m['scale'], m['pix'], keys, Z)]
    im = np.concatenate([np.concatenate(im[:2], 1), np.concatenate(im[2:], 1)]) if m['quad'] else np.concatenate(im, 1); im = Image.fromarray((im * 255 + np.random.default_rng(i).random(im.shape[:2])[..., None]).clip(0, 255).astype(np.uint8)); w, h = im.size; dr = ImageDraw.Draw(im); fo = ImageFont.load_default(size=h // 40)
    for t, xy, an in m['note']: dr.text((xy[0] * w, xy[1] * h), t, fill=(205, 210, 216), font=fo, anchor=an, stroke_width=1, stroke_fill=(0, 0, 0))
    im.save(out, quality=95, subsampling=0)
    if not os.environ.get('KEEP'): [os.remove(raw + q) for q in ('.npy', '.wide.npy') if os.path.exists(raw + q)]


class Reel:
    """Frames are first kept as linear light, in any order and by several processes; then developed in order with an exposure that follows
    the scene with a lag of about eight frames."""
    def __init__(self, out, name, n): self.d = os.path.join(out, name + '.frames'); self.o, self.name, self.n = out, name, n; os.makedirs(self.d, exist_ok=True)
    def raw(self, i): return os.path.join(self.d, f'r{i:05d}')
    def path(self, i): return os.path.join(self.d, f'{i:05d}.jpg')
    def todo(self): return [i for i in range(WORK, self.n, OF) if not os.path.exists(self.raw(i) + '.json')]
    def put(self, i, parts, note, floor=0., meter=F.meter, quad=False, glare=.35, **m):
        """parts: (xyz, pixel size, surroundings or None). Each is metered, with a share for what lies just outside it; none is lifted above the first by more than 1/floor."""
        keys = [max(meter(p[0], **m), 0 if p[2] is None else .2 * meter(p[2], **m)) for p in parts]; keys = [max(q, floor * keys[0]) for q in keys]; sc = [max(float(x.max()), 0 if y is None else float(y.max()), 1e-30) / 6e4 for x, _, y in parts]
        np.save(self.raw(i) + '.npy', np.stack([(x / k).astype(np.float16) for (x, _, y), k in zip(parts, sc)]))
        if parts[0][2] is not None: np.save(self.raw(i) + '.wide.npy', np.stack([(y / k).astype(np.float16) for (_, _, y), k in zip(parts, sc)]))
        json.dump(dict(keys=keys, scale=sc, pix=[p[1] for p in parts], wide=parts[0][2] is not None, note=note, quad=quad, glare=glare), open(self.raw(i) + '.tmp', 'w')); os.replace(self.raw(i) + '.tmp', self.raw(i) + '.json')
    def end(self):
        if WORK: return
        while any(not os.path.exists(self.raw(i) + '.json') for i in range(self.n)): time.sleep(2)
        from concurrent.futures import ProcessPoolExecutor
        k = np.log([json.load(open(self.raw(i) + '.json'))['keys'] for i in range(self.n)]); a = 1. if STILLS else .13
        for i in range(1, self.n): k[i] = (1 - a) * k[i - 1] + a * k[i]
        with ProcessPoolExecutor(3) as p: list(p.map(_develop, [(self.raw(i), self.path(i), np.exp(k[i]).tolist(), i) for i in range(self.n) if os.path.exists(self.raw(i) + '.npy')], chunksize=4))
        if not STILLS: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(self.d, '%05d.jpg'), '-c:v', 'libx264', '-crf', '19', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(self.o, self.name + '.mp4')], check=True)


def keyed(x, k, v):
    """Smooth curve through values at keys: monotone cubic, so no overshoot."""
    k, v = np.asarray(k, float), np.asarray(v, float); s = np.diff(v) / np.diff(k); m = np.concatenate([[0], np.where(s[1:] * s[:-1] > 0, 2 * s[1:] * s[:-1] / np.where(s[1:] + s[:-1] == 0, 1, s[1:] + s[:-1]), 0), [0]]); i = int(np.clip(np.searchsorted(k, x) - 1, 0, len(k) - 2)); h = k[i + 1] - k[i]; t = np.clip((x - k[i]) / h, 0, 1)
    return v[i] * (1 + 2 * t) * (1 - t)**2 + h * m[i] * t * (1 - t)**2 + v[i + 1] * t * t * (3 - 2 * t) + h * m[i + 1] * t * t * (t - 1)


def words(r, a, tau_left, yaw, extra=''):
    rp = H.rplus(a); y = yaw % 360; look = 'towards the hole' if min(y, 360 - y) < 30 else 'straight out' if abs(y - 180) < 30 else 'sideways' if min(abs(y - 90), abs(y - 270)) < 40 else 'round'
    where = f'{r / rp:.2f} horizon radii' if r / rp >= .095 else f'{r / rp:.3f} horizon radii'; clock = f'{tau_left * TM:.1f} s left' if tau_left * TM > .95 else f'{tau_left * TM * 1000:.0f} ms left'
    return [(where + ('   outside' if r > rp else '   INSIDE THE HORIZON'), (.02, .965), 'ls'), (f'{clock} on your own clock', (.5, .965), 'ms'), ('looking ' + look + extra, (.98, .965), 'rs')]


def journey(out, name, w, h, sec, a, th, gas, r0, rend, keys, both=False, N=32, L=0., E=1., **m):
    """One unbroken fall. Film time runs evenly in ln(r - r_end), so the last moments are slowed more and more. keys: (r, yaw, pitch, fov)."""
    fl = F.Fly(a, th=th, gas=gas, rend=rend, r0=max(r0 * 1.05, 60.), L=L, E=E); off = H.rminus(a) if a else 0.; n = NF or int(sec * FPS); R = Reel(out, name, n); K = np.array(keys, float); lk = -np.log(K[:, 0] - off); T = fl.path.t[-1]; dtc = T + (math.sqrt(2) / 3 * rend**1.5 if not a else 0)
    for i in R.todo():
        t = time.time(); r = off + math.exp(math.log(r0 - off) + i / (n - 1) * math.log((rend * 1.0001 - off) / (r0 - off))); x = -math.log(r - off); yaw, pit, fov = (keyed(x, lk, K[:, j]) for j in (1, 2, 3)); s = fl.state(r); cam = C.Camera(F.aim(yaw, pit), (0, 0, 1), fov=fov, w=w // (2 if both else 1), h=h); ss = 10 if not a and r < .035 else 4 if not a and r < .07 else 2 if gas is not None and r < H.rplus(a) else 1; p = []
        for o in ((1., 0.) if both else (1.,)): f = lambda c, k: fl.frame(s, c, on=o, N=N, ss=k); p.append((f(cam, ss), cam.pix, F.around(cam, f, 4 if ss >= 4 else 2)))
        note = words(r, a, dtc - fl.path.time_of(r), yaw)
        if both: note += [('as the falling eye sees it', (.02, .03), 'lt'), ('own-motion effects off', (.52, .03), 'lt')]
        R.put(i, p, note, **m)
        if i % 20 == 0: print(name, i, 'of', n, 'r %.4f' % r, '%.1f s' % (time.time() - t), flush=True)
    R.end(); print(name, 'done', flush=True)


# ---- fast passes and faster than light ---------------------------------------------------------------------------------------------
import observer as O, flyby as P, warp as W, sky2 as Y
CEN = O.unit([-1, .12, .04]); PSUN, SSUN = [.72, -.35, .42], [-.35, -.75, .5]                # the middle of the Milky Way; where the light comes from
def pass_view(kind, v, tau, on, w, h, ss=2, own_sky=True, fov=None, sky=True):
    """The thing held in view while the camera (or the thing) goes by at v. tau: camera clock from closest approach."""
    b = np.array([0, v, 0.]) if kind == 0 else np.array([v, 0, 0.]); eye = P.eye_at(tau, [4.6, 0, 1.35] if kind == 0 else [0, -11.5, 4.6], b); d = O.to_ship(O.unit(-eye)[None], b)[0][0]; cam = C.Camera(d, (0, 0, 1), fov=fov or (62 if kind == 0 else 76), w=w, h=h)
    return P.view(kind, cam, eye, b, PSUN if kind == 0 else SSUN, on, F.sky() if sky else None, ss, own_sky=own_sky), cam


def meter_thing(x, head=9.):
    """Reads the thing in the middle of the view."""
    h, w = x.shape[:2]; y = x[h // 5:-h // 5, w // 5:-w // 5, 1]; y = y[y > 0]; b = np.sort(y)[-max(len(y) // 1500, 4):].mean(); return float(max(np.percentile(y, 80), np.percentile(y, 98) / head, b / 250))


def clocks(v, n, kind):
    """Camera clock through a pass, even steps of the SEEN angle, so the slow swing-by is not lost between frames."""
    b = np.array([0, v, 0.]); g = O.gamma(b); far = 15. if kind == 0 else 34.; miss = 4.8 if kind == 0 else 12.4; t = np.linspace(-far * (1.25 if v > .8 else 1), far, 4000) / (g * v); y = v * g * t; c = np.stack([-miss * np.ones(4000), -y, 0 * y], -1); d = O.to_ship(O.unit(c), b)[0]; a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); a = np.abs(a - a[0]) + .25 * np.linspace(0, np.ptp(a), 4000); return np.interp(np.linspace(a[0], a[-1], n), a, t)


def passing(o, name, kind, v, sec, four=False, w=1600, h=900):
    n = NF or int(sec * FPS); R = Reel(o, name, n); T = clocks(v, n, kind); sets = [((1, 0, 0), 'shape only'), ((1, 1, 0), 'shape and colour'), ((1, 0, 1), 'shape and beaming'), ((1, 1, 1), 'all together')] if four else [((1, 1, 1), '')]
    for i in R.todo():
        x = [pass_view(kind, v, T[i], on, w, h, 1 if four else 2) for on, _ in sets]; R.put(i, [(a, c.pix, None) for a, c in x], [(f'{v:g} c', (.02, .965), 'ls')] + [(t, (.012 + .5 * (j % 2), .018 + .5 * (j // 2)), 'lt') for j, (_, t) in enumerate(sets)], meter=meter_thing, quad=four)
        if i % 20 == 0: print(name, i, 'of', n, flush=True)
    R.end(); print(name, 'done', flush=True)


def ftl_plan(u):
    """One unbroken run. -> (rocket speed, bubble speed used for the picture, words). Rocket effects slide off, a bubble grows round the plain
    view to 10 c, then its effects slide off (the picture's bubble speed goes to zero) while the ship keeps its 10 c: plain travel mode."""
    s = lambda a, b: float(F.smooth((u - a) / (b - a)))
    if u < .20: b = .9 * s(0, .20); return b, 0., f'rocket, {b:.2f} c'
    if u < .28: return .9 * (1 - s(.20, .28)), 0., '0.90 c, own-motion effects sliding off'
    if u < .84: x = (u - .28) / .56; v = 10 * float(F.smooth(x))**1.6; return 0., v, f'warp bubble (hypothetical), {v:.2f} c'
    return 0., 10 * (1 - s(.84, .97)), 'plain travel mode, 10 c, effects off' if u > .97 else '10 c, effects sliding off'


def ftl_view(cam, beta, v):
    T = np.stack([CEN, *(lambda s: (s, np.cross(CEN, s)))(O.unit(np.cross([0, 0, 1], CEN)))]); a, th, gt, _ = W.bridge_table(W.steady(v), n=4096) if v > 1e-6 else (None,) * 4
    def f(d, k):
        q, g = O.to_stars(d, CEN * beta) if beta else (d, np.ones(d.shape[:-1])); dk = np.zeros(g.shape, bool)
        if v > 1e-6: e = q @ T.T; r = np.hypot(e[..., 1], e[..., 2]); an = np.arctan2(r, e[..., 0]); t = np.interp(an, a, th); G2 = np.interp(an, a, gt); dk = G2 < 1e-3; r = r + 1e-300; q = np.stack([np.cos(t), np.sin(t) * e[..., 1] / r, np.sin(t) * e[..., 2] / r], -1) @ T; g = g * np.maximum(G2, 1e-3)
        return q, g, dk, np.ones(g.shape), np.zeros(d.shape)
    return Y.view(F.sky(), cam, f)


def ftl(o, sec=32):
    n = NF or int(sec * FPS); R = Reel(o, 'rocket-bubble-travel', n); side = np.cross([0, 0, 1], CEN); cams = [C.Camera(q, (0, 0, 1), fov=84, w=640, h=720) for q in (CEN, side, -CEN)]
    for i in R.todo():
        b, v, t = ftl_plan(i / (n - 1)); R.put(i, [(ftl_view(c, b, v), c.pix, F.around(c, lambda q, k: ftl_view(q, b, v))) for c in cams], [(t, (.5, .965), 'ms'), ('ahead', (.17, .03), 'mt'), ('sideways', (.5, .03), 'mt'), ('behind', (.83, .03), 'mt')], pc=90, floor=1 / 3e4)
        if i % 20 == 0: print('ftl', i, 'of', n, flush=True)
    R.end(); print('ftl done', flush=True)


# r, yaw (0 = at the hole, 180 = straight out), pitch, field of view
ROUND = [(40, 0, 0, 62), (8, 0, 0, 84), (2.6, 12, 0, 100), (1.9, 30, 0, 104), (1.1, 92, 4, 104), (.62, 178, 10, 104), (.40, 182, 6, 104), (.2, 262, 0, 104), (.085, 316, 0, 106), (.045, 306, 0, 106), (.024, 275, 0, 104), (.016, 274, 0, 104)]
SPIN = [(40, 0, 0, 62), (8, 0, 0, 84), (2.4, 14, 0, 100), (1.45, 40, 0, 104), (1.05, 95, 4, 104), (.80, 178, 14, 104), (.70, 184, 12, 104), (.62, 262, 4, 104), (.585, 312, 0, 106), (.574, 318, 0, 106), (.568, 286, 0, 104), (.5665, 282, 0, 104)]
rad = math.radians
FILMS = dict(
    fall=lambda o: journey(o, 'fall-no-spin', 1600, 900, 44, 0., rad(80), None, 40., .016, ROUND, pc=92),
    fallgas=lambda o: journey(o, 'fall-no-spin-gas', 1280, 720, 28, 0., rad(79), G.Gas(0., tau=1.2e-11), 40., .016, ROUND, pc=90),
    spin=lambda o: journey(o, 'fall-spin-0.9-fed', 1280, 720, 28, .9, rad(77), G.Gas(.9, tau=9.), 40., H.rminus(.9) + .0025, SPIN, pc=88),
    pair=lambda o: journey(o, 'fall-on-and-off', 1920, 540, 24, 0., rad(80), None, 40., .016, ROUND, both=True, pc=92),
    planet=lambda o: passing(o, 'pass-planet-0.9c', 0, .9, 12, True, 960, 540),
    planet99=lambda o: passing(o, 'pass-planet-0.99c', 0, .99, 10),
    station=lambda o: passing(o, 'pass-station-0.9c', 1, .9, 12),
    station5=lambda o: passing(o, 'pass-station-0.5c', 1, .5, 10, w=1280, h=720),
    ftl=ftl,
)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for k in sys.argv[2:]: FILMS[k](sys.argv[1])
