"""Clips. python films.py OUT name ...   FRAMES=n STILLS=1 writes n frames as pictures. Every clip can be stopped and started again."""
import json, math, os, subprocess, sys, time
import numpy as np
import hole as H, gas as G, fly as F, camera as C
FPS = 24; NF = int(os.environ.get('FRAMES', 0)); STILLS = bool(os.environ.get('STILLS')); TM = 4.3e6 * 4.9255e-6      # seconds per GM/c3 for the hole in the middle of the Milky Way


class Reel:
    """Frames on disc, exposure that follows with a lag of about a second."""
    def __init__(self, out, name, n): self.d = os.path.join(out, name + '.frames'); self.o, self.name, self.n = out, name, n; os.makedirs(self.d, exist_ok=True); f = self.f = os.path.join(self.d, 'keys.json'); self.k = json.load(open(f)) if os.path.exists(f) else {}
    def todo(self): return [i for i in range(self.n) if not os.path.exists(self.path(i))]
    def path(self, i): return os.path.join(self.d, f'{i:05d}.jpg')
    def put(self, i, parts, note, **m):
        """parts: (xyz, pixel size) side by side. All share one exposure unless `own`."""
        from PIL import Image, ImageDraw, ImageFont
        keys = [F.meter(x, **m) for x, _ in parts]; p = self.k.get(str(i - 1)); a = .10 if p and not STILLS else 1.; keys = [float(np.exp((1 - a) * math.log(p[j]) + a * math.log(q))) if p else q for j, q in enumerate(keys)]; self.k[str(i)] = keys
        im = np.concatenate([C.develop(x, px, 0, q, .6)[0] for (x, px), q in zip(parts, keys)], 1); im = Image.fromarray((im * 255 + np.random.default_rng(i).random(im.shape[:2])[..., None]).clip(0, 255).astype(np.uint8)); w, h = im.size; dr = ImageDraw.Draw(im); fo = ImageFont.load_default(size=h // 40)
        for t, xy, an in note: dr.text((xy[0] * w, xy[1] * h), t, fill=(205, 210, 216), font=fo, anchor=an, stroke_width=1, stroke_fill=(0, 0, 0))
        im.save(self.path(i), quality=95, subsampling=0); json.dump(self.k, open(self.f, 'w'))
    def end(self):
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
        t = time.time(); r = off + math.exp(math.log(r0 - off) + i / (n - 1) * math.log((rend * 1.0001 - off) / (r0 - off))); x = -math.log(r - off); yaw, pit, fov = (keyed(x, lk, K[:, j]) for j in (1, 2, 3)); s = fl.state(r); cam = C.Camera(F.aim(yaw, pit), (0, 0, 1), fov=fov, w=w // (2 if both else 1), h=h); ss = 10 if not a and r < .035 else 4 if not a and r < .07 else 2 if gas is not None and r < H.rplus(a) else 1; p = [(fl.frame(s, cam, on=o, N=N, ss=ss), cam.pix) for o in ((1., 0.) if both else (1.,))]
        note = words(r, a, dtc - fl.path.time_of(r), yaw)
        if both: note += [('as the falling eye sees it', (.02, .03), 'lt'), ('own-motion effects off', (.52, .03), 'lt')]
        R.put(i, p, note, **m)
        if i % 20 == 0: print(name, i, 'of', n, 'r %.4f' % r, '%.1f s' % (time.time() - t), flush=True)
    R.end(); print(name, 'done', flush=True)


# r, yaw (0 = at the hole, 180 = straight out), pitch, field of view
ROUND = [(40, 0, 0, 62), (8, 0, 0, 84), (2.6, 12, 0, 100), (1.9, 30, 0, 104), (1.1, 92, 4, 104), (.62, 178, 10, 104), (.40, 182, 6, 104), (.2, 262, 0, 104), (.085, 316, 0, 106), (.045, 306, 0, 106), (.024, 275, 0, 104), (.016, 274, 0, 104)]
SPIN = [(40, 0, 0, 62), (8, 0, 0, 84), (2.4, 14, 0, 100), (1.45, 40, 0, 104), (1.05, 95, 4, 104), (.80, 178, 14, 104), (.70, 184, 12, 104), (.62, 262, 4, 104), (.585, 312, 0, 106), (.574, 318, 0, 106), (.568, 286, 0, 104), (.5665, 282, 0, 104)]
rad = math.radians
FILMS = dict(
    fall=lambda o: journey(o, 'fall-no-spin', 1600, 900, 44, 0., rad(80), None, 40., .016, ROUND, pc=92),
    fallgas=lambda o: journey(o, 'fall-no-spin-gas', 1280, 720, 36, 0., rad(79), G.Gas(0., tau=1.2e-11), 40., .016, ROUND, pc=90),
    spin=lambda o: journey(o, 'fall-spin-0.9-fed', 1280, 720, 36, .9, rad(77), G.Gas(.9, tau=9.), 40., H.rminus(.9) + .0025, SPIN, pc=88),
    pair=lambda o: journey(o, 'fall-on-and-off', 1920, 540, 30, 0., rad(80), None, 40., .016, ROUND, both=True, pc=92),
)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for k in sys.argv[2:]: FILMS[k](sys.argv[1])
