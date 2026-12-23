"""Clips, 1280 x 720. python clips.py OUT name ...   (FRAMES=8 with STILLS=1 writes a few frames as pictures instead)"""
import os, subprocess, sys, time
import numpy as np
import observer as O, camera as C, sky as K, deep as D, warp as W, planet as P, scenes as X
import sheets as H

W0, H0 = 1280, 720; CEN = H.CEN; NF = int(os.environ.get('FRAMES', 0)); STILLS = bool(os.environ.get('STILLS'))


class Film:
    """Meters every frame like a camera with a slow iris, and says nothing with sudden jumps."""
    def __init__(self, name, fps=20): self.name, self.fps, self.k, self.p, self.i = name, fps, None, None, 0
    def add(self, xyz, cam, pc, note=''):
        from PIL import Image, ImageDraw, ImageFont
        Y = xyz[..., 1]; key = float(np.percentile(Y[Y > 0], pc)) if np.isscalar(pc) else pc[0]; self.k = key if self.k is None or STILLS else float(np.exp(.8 * np.log(self.k) + .2 * np.log(key))); im, _ = C.develop(xyz, cam.pix, 0, self.k)
        q = Image.fromarray((im * 255 + np.random.default_rng(self.i).random(im.shape[:2])[..., None]).clip(0, 255).astype(np.uint8)); ImageDraw.Draw(q).text((22, H0 - 40), note, fill=(225, 225, 225), font=ImageFont.load_default(size=22), stroke_width=2, stroke_fill=(0, 0, 0))
        if STILLS: q.save(os.path.join(OUT, f'{self.name}-{self.i:03d}.png'))
        else:
            if self.p is None: self.p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W0}x{H0}', '-r', str(self.fps), '-i', '-', '-c:v', 'libx264', '-crf', '19', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(OUT, self.name + '.mp4')], stdin=subprocess.PIPE)
            self.p.stdin.write(np.asarray(q).tobytes())
        self.i += 1
    def end(self):
        if self.p: self.p.stdin.close(); self.p.wait()
        print(self.name, self.i, 'frames', flush=True)


def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def speed_up():
    """Steady felt thrust from rest to 0.9999 c, looking ahead."""
    f = Film('clip-speed-up'); s = H.sky(); n = NF or 168; cam = C.Camera(CEN, fov=90, w=W0, h=H0)
    for w in 4.952 * smooth(np.linspace(-.04, 1.04, n))**1.0: b = np.tanh(w); f.add(K.flat_view(s, cam, CEN * b, ss=1), cam, np.interp(w, [0, .55, 1.47, 2.65, 4.0, 4.95], [86, 88, 93, 98.2, 99.5, 99.93]), f'{b:.4f} c')
    f.end()


def galaxy_pass():
    """Past the spiral at 0.7 c, turning to keep it in view. Each frame is the still view from that event, boosted."""
    f = Film('clip-galaxy-pass'); g, pts = H.gal(); far = H.field(); n = NF or 120; fl = O.unit([-.35, 1., -.06]); mid = np.array([10.5, -3., 3.6])
    for u in np.linspace(-20, 17, n):
        e = mid + fl * u; c = O.unit(np.array([1.5, 0, 0]) - e); d = O.to_ship(c[None], fl * .7)[0][0]; cam = C.Camera(d, fov=72, w=W0, h=H0); x = X.galaxy_view(g, e, fl * .7, cam, ss=1, points=pts); far.draw(x, cam, fl * .7); Y = x[..., 1]; lit = Y[Y > .02 * np.percentile(Y, 99.5)]; f.add(x, cam, [float(np.percentile(lit, 62))], '0.7 c')   # meter the galaxy, not the empty sky
    f.end()


def planet_pass():
    """Past the ocean world at 0.6 c. It turns, reddens and swells as it falls behind."""
    f = Film('clip-planet-pass'); s = H.sky(); n = NF or 96; fl = np.array([0, 1., 0]); b = .6
    for u in 9 * np.sinh(np.linspace(-1.5, 1.5, n)) / np.sinh(1.5) + 1.5:
        e = np.array([2.7, 0, .45]) + fl * u; r = np.linalg.norm(e); d, g = O.to_ship(O.unit(-e)[None], fl * b); cam = C.Camera(d[0], fov=62, w=W0, h=H0); x = P.view(cam, e, fl * b, O.unit([.9, -.55, .3]), s); th = min(np.arcsin(1 / r) / g[0], .5); yy, xx = np.mgrid[0:H0, 0:W0]; on = np.hypot(xx - W0 / 2, yy - H0 / 2) * cam.pix < th * .7
        f.add(x, cam, [max(float(np.percentile(x[..., 1][on], 75)), 1.) * .9], f'0.6 c')
    f.end()


def let_go():
    """Held still at r = 9 above a hole without spin, lowered to 4, then dropped to the edge."""
    f = Film('clip-let-go'); s = H.sky(); n = NF or 168; m = n * 5 // 12; T = H.TURN; tau, r, v = D.drop(4.)
    for i in range(n):
        if i < m: R = 9 - 5 * smooth(i / (m - 1)); b = 0.; note = f'held still at r = {R:.2f} GM/c2'
        else: q = tau[-1] * ((i - m) / (n - 1 - m)); R = float(np.interp(q, tau, r)); b = -float(np.interp(q, tau, v)); note = f'falling, r = {R:.2f} GM/c2, {-b:.2f} c past those held still'
        cam = C.Camera([-1, 1.25, 0], fov=112, w=W0, h=H0); Q, g, k, mesh = D.still_hole(cam, max(R, 2.02), b, turn=T); f.add(K.map_view(s, cam, Q, g, k, mesh, 4), cam, 90, note)
    f.end()


def modes(u):
    """The way from fast flight to a bubble, u from 0 to 1: brake to rest, then raise a bubble round the resting ship.
    At the join both descriptions are plain flat space at rest, so nothing jumps. -> (ship speed, bubble speed)"""
    return .9 * (1 - smooth(u / .36)), 3. * smooth((u - .40) / .55)


def hand_over():
    f = Film('clip-hand-over'); s = H.sky(); n = NF or 168; span = 60.; T = D.axis_frame(CEN); look = O.unit(CEN + .75 * np.cross([0, 0, 1], CEN)); cam = C.Camera(look, fov=118, w=W0, h=H0)
    for i in range(n):
        u = i / (n - 1); b, v = modes(u); t = u * span
        if v == 0: x = K.flat_view(s, cam, CEN * b, ss=1); note = f'ordinary flight, {b:.2f} c'
        else: hist = W.ramp(lambda q: modes(q / span)[1], 0., span * 1.001, 1500); x = D.bubble_view(s, cam, hist, turn=T, t=t)[0]; note = f'inside a bubble, {v:.2f} c'
        f.add(x, cam, 90, note)
    f.end()


ALL = [speed_up, galaxy_pass, planet_pass, let_go, hand_over]
if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    for c in ALL:
        if len(sys.argv) < 3 or c.__name__ in sys.argv[2:]: t = time.time(); c(); print('%.0f s' % (time.time() - t), flush=True)
