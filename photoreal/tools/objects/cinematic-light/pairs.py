"""Step 1: the same traced light developed the old way and with the three causes taken out. python3 pairs.py RAWDIR OUTDIR name[:subject text] ...
OLD: each scene's own developing as it stood. NEW: the SAME film curve, but lift 0, no extra .45 stop, and the meter on surfaces the sun reaches (known from the tracer, not guessed).
Prints lit against shade in the light itself and in the finished picture. Lit: over 80 % of the sun arrives. Shade: turned to the sun but under 5 % arrives. Same pixels, within 150 m, in all three."""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/../living-ground', H + '/../photo-real', H + '/../living-places', H + '/../planet-giants']
import importlib.util as U
def take(name, path): s = U.spec_from_file_location(name, path); m = U.module_from_spec(s); s.loader.exec_module(m); return m
new = take('cinedev', H + '/develop.py'); old = take('develop', H + '/../living-ground/develop.py'); sys.modules['develop'] = old; place = take('placefilm', H + '/../living-places/film.py'); cam = take('cam', H + '/../photo-real/camera.py'); L = new.LUM
lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
def masks(raw):
    if os.path.exists(raw + '.raw.aov'): b = open(raw + '.raw.aov', 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); a = np.frombuffer(b[8:], '<f4').reshape(h, w, 4); near = a[..., 3] < 150
    else: b = open(raw + '.lit', 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); a = np.frombuffer(b[8:8 + 12 * int(w) * int(h)], '<f4').reshape(h, w, 3); near = np.ones(a.shape[:2], bool)
    f = a[..., 1]; v = np.minimum(a[..., 0], f) / np.maximum(f, 1e-6); k = (f > .6) & near; return k & (v > .8), k & (v < .05)
gm = lambda y, k: float(np.exp(np.log(np.maximum(y[k], 1e-6)).mean()))
def ratio(y, m): return gm(y, m[0]) / gm(y, m[1])
def word(d, xy, t, size):
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size); b = d.textbbox(xy, t, font=f); d.rectangle((b[0] - 10, b[1] - 8, b[2] + 10, b[3] + 8), fill=(0, 0, 0)); d.text(xy, t, font=f, fill=(255, 255, 255))
def side(a, b, path, la, lb, w=1600):
    """OLD left, NEW right, names written on the picture."""
    A, B = [Image.fromarray(x) if not isinstance(x, Image.Image) else x for x in (a, b)]; h = round(A.height * w / A.width); S = Image.new('RGB', (2 * w + 12, h), (255, 255, 255)); d = ImageDraw.Draw(S)
    for i, (m, t) in enumerate(((A, la), (B, lb))): S.paste(m.resize((w, h), Image.LANCZOS), (i * (w + 12), 0)); word(d, (i * (w + 12) + 26, 24), t, w // 45)
    S.save(path)
def two(raw):
    """old picture, new picture (8 bit), traced luminance"""
    if os.path.exists(raw + '.raw'):
        im, m = old.load(raw + '.raw'); k = masks(raw); v = dict(x.split(' ', 1) for x in open(raw + '.view').read().split('\n') if ' ' in x); st, lf = float(v.get('stops', 0)), float(v.get('lift', .2)); im = place.lone(im)
        a = old.film(im, m, st, 0, lf, 1); sun, sky, s = m[:3], m[3:6], m[6]; card = (sun @ L * max(s, .5) + sky @ L * np.pi) / np.pi / 1.5; y = im[..., :3] @ L; b = old.film(im, m, np.log2(.18 / (gm(y, k[0]) / card)) - .45, 0, 0, 0); return a, b, y, k
    x = cam.load(raw + '.f32'); li = cam.load.light; k = masks(raw); f = lambda y: (np.clip(cam.srgb(y), 0, 1) * 255 + .5).astype(np.uint8); y = x @ L; a = f(cam.develop(x, light=li)); b = f(cam.develop(x, light=li, gain=.18 / gm(y, k[0]))); return a, b, y, k
def shared(raw, y, k):
    """The same light through the shared developing step, the lit surfaces on middle grey."""
    a, m = new.load(raw + ('.raw' if os.path.exists(raw + '.raw') else '.f32')); return new.develop(a, new.Film(gain=.18 / gm(y, k[0]), white=m['white']))
if __name__ == '__main__':
    d, o = sys.argv[1:3]; os.makedirs(o, exist_ok=True); rows = []
    for n in sys.argv[3:]:
        a, b, y, k = two(f'{d}/{n}'); da, db = [lin(x / 255.) @ L for x in (a, b)]; r = dict(name=n, light=ratio(y, k), old=ratio(da, k), new=ratio(db, k), lit=float(k[0].mean()), shade=float(k[1].mean()), o=new.spread(a), n=new.spread(b)); rows.append(r)
        side(a, b, f'{o}/{n}.png', 'OLD', 'NEW: same light, lift 0, metered for the lit subject'); c = shared(f'{d}/{n}', y, k); dc = lin(c / 255.) @ L; r['shared'] = ratio(dc, k); r['s'] = new.spread(c); os.makedirs(o + '/shared', exist_ok=True); side(a, c, f'{o}/shared/{n}.png', 'OLD', 'NEW: same light, the shared developing step'); print(f"| {n} | {r['light']:.1f} | {r['old']:.1f} | {r['new']:.1f} | {r['shared']:.1f} | {r['o']['black']:.1%} / {r['o']['white']:.1%} | {r['n']['black']:.1%} / {r['n']['white']:.1%} | {r['s']['black']:.1%} / {r['s']['white']:.1%} |", flush=True)
    json.dump(rows, open(f'{o}/numbers.json', 'w'), indent=1)
