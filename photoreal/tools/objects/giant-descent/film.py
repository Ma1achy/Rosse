"""One unbroken fall from orbit into the dark. python3 film.py OUTDIR [plan|frames a b|join]
One scene, one march, one light solve: nothing is swapped on the way down. Clouds stand still (the fall is far faster than weather); lightning flickers.
The eye opens slowly: exposure follows the scene with a lag and stops at a limit, after which dark stays dark."""
import os, sys, time, subprocess
import numpy as np
from scipy.interpolate import PchipInterpolator as P
import scene as SC
FPS, W, H = 24, 1024, 576              # drawn size; joined at 1280 x 720
# second, height km, x east, y north, yaw, pitch, field of view
KEYS = np.array([[0, 52000, 0, -7000, -8, -74, 62], [3.0, 14000, 0, -4200, 0, -60, 62], [6.0, 2600, 0, -900, 14, -44, 62], [8.4, 420, 20, -260, 30, -26, 64], [10.4, 78, 40, -110, 40, -13, 68], [12.2, 34, 52, -84, 48, -9, 72], [13.8, 13, 62, -66, 56, -4, 74], [15.0, 1., 70, -56, 62, 1, 76],
    [17.4, -9, 78, -42, 66, 4, 76], [19.6, -30, 80, -36, 60, 6, 76], [21.6, -56, 78, -32, 54, 8, 76], [23.2, -84, 74, -28, 50, 14, 76], [24.8, -150, 70, -26, 48, 20, 76], [26.6, -260, 68, -24, 46, 14, 76], [28.2, -350, 66, -22, 45, 2, 76], [29.5, -385, 65, -21, 44, -4, 76]], float)
FLASH = [(95, 10, -48, 3), (60, 45, -40, 5), (110, -60, -52, 8)]; STROKES = [(21.9, 1, .12), (22.04, 1, .07), (23.0, 0, .16), (23.14, 0, .08), (24.1, 1, .5), (24.22, 1, .3), (24.5, 1, .2), (25.2, 2, .8), (25.3, 2, .5), (25.9, 0, 1.), (26.02, 0, .6), (26.7, 1, 4.), (26.8, 1, 2.5)]
END = KEYS[-1, 0]; N = int(END * FPS) + 1
_z = P(KEYS[:, 0], np.arcsinh(KEYS[:, 1] / 25.)); _o = [P(KEYS[:, 0], np.arcsinh(KEYS[:, k] / 40.)) for k in (2, 3)] + [P(KEYS[:, 0], KEYS[:, k]) for k in (4, 5, 6)]
def cam(t): t = min(t, END); return float(40 * np.sinh(_o[0](t))), float(40 * np.sinh(_o[1](t))), float(25 * np.sinh(_z(t))), *(float(f(t)) for f in _o[2:])
def flashes(t): a = np.zeros(len(FLASH)); [a.__setitem__(k, a[k] + s * np.exp(-(t - t0) / .05)) for t0, k, s in STROKES if t >= t0 - 1e-6]; return list(np.where(a > .004, a, 0))
def scene(): s = SC.Scene('jupiter', -92.55, -17.2, (25, 100), blocks=SC.FULL, zdeep=-560.); [s.flash(*f[:3], seed=f[3]) for f in FLASH]; return s
def draw(s, t, w, h, spp, q, fl=None, seed=0): x, y, z, ya, pi, fo = cam(t); return s.light(s.raw(w, h, x, y, z, yaw=ya, pitch=pi, fov=fo, spp=spp, q=q, flash=flashes(t) if fl is None else fl, seed=seed, save=.06, done=.015))
MOST, DUSK = 2.5, 20.              # widest the eye opens (mid grey at 0.1 cd/m2, dim indoor light), and the scene light in cd/m2 below which it falls behind: dim stays dim
def eye(X, level=.25): e = SC.meter(X, level); Y = level / e; return min(e * min(1., (Y / DUSK)**.22), MOST)
def meter(s, f):
    """Exposure for the whole fall from small frames without lightning, then smoothed over a second."""
    if os.path.exists(f): return np.load(f)
    T = np.arange(0, END + .01, .25); e = np.array([eye(draw(s, t, 128, 72, 1, 2., [0.] * len(FLASH))) for t in T]); l = np.log(e); k = np.exp(-.5 * (np.arange(-6, 7) / 2.2)**2); l = np.convolve(np.pad(l, 6, mode='edge'), k / k.sum(), 'valid'); np.save(f, np.stack([T, np.exp(l)])); return np.load(f)
def label(img, s, z):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(img); d = ImageDraw.Draw(im); p = s.bar(z) if z < s.top else 0.; T = s.kelvin(z) if z < s.top else 0.; pt = 'below 0.0001 bar' if p < 1e-4 else f'{p:.4f} bar' if p < .01 else f'{p:.2f} bar' if p < 10 else f'{p:.0f} bar'
    zt = f'{z:,.0f} km above 1 bar' if z >= 0 else f'{-z:,.0f} km below 1 bar'; tt = f'{T:.0f} K' if p >= 1e-4 else 'space'
    try: ft = ImageFont.truetype('DejaVuSans.ttf', 17)
    except OSError: ft = ImageFont.load_default(17)
    for i, q in enumerate((pt, tt, zt)): d.text((25, img.shape[0] - 92 + 23 * i + 1), q, font=ft, fill=(0, 0, 0)); d.text((24, img.shape[0] - 92 + 23 * i), q, font=ft, fill=(225, 225, 225))
    return np.array(im)
def frame(s, i, E, out, q=1.5):
    t = i / FPS; spp = 3 if t < 9 else 2 if t < 14.5 or t > 24.5 else 1; X = draw(s, t, W, H, spp, q, seed=i); im = SC.develop(X, float(np.interp(t, *E))); SC.save(f'{out}/p{i:04d}.png', im)
def join(out, s):
    """Two films from one set of frames: plain, and with pressure, temperature and height in the corner."""
    from PIL import Image
    for lab in (0, 1):
        c = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1280x720 -r {FPS} -i - -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart {out}/descent{"-labelled" if lab else ""}.mp4'.split(), stdin=subprocess.PIPE)
        for i in range(N): im = np.array(Image.open(f'{out}/f/p{i:04d}.png').convert('RGB').resize((1280, 720), Image.LANCZOS)); c.stdin.write((label(im, s, cam(i / FPS)[2]) if lab else im).tobytes())
        c.stdin.close(); c.wait()
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out + '/f', exist_ok=True); s = scene(); E = meter(s, out + '/meter.npy'); a, b = (int(v) for v in sys.argv[2:4]) if len(sys.argv) > 3 else (0, N)
    for i in range(a, b):
        if not os.path.exists(f'{out}/f/p{i:04d}.png'): t = time.time(); frame(s, i, E, out + '/f'); print(i, f'{cam(i / FPS)[2]:.0f} km {time.time() - t:.1f} s', flush=True)
    if len(sys.argv) < 4: join(out, s)
