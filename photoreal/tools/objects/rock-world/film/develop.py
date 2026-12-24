"""Linear floats to pictures. python3 develop.py IN.eye OUT.png [stops=0] [white=2600] ; the same for .heat and .sound, each with its key.
eye: exposure in stops, white balance as a film made for that lamp heat, wide glare, a shoulder in the highlights. heat and sound: a labelled key, which is not light."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
def load(p):
    b = open(p, 'rb').read(); w, h, n, _ = np.frombuffer(b[:16], '<u4'); return np.frombuffer(b[16:], '<f4').reshape(h, w, n).astype(np.float32)
def blur(a, s):
    if s < 0.3: return a
    if s > 6:                                                        # wide blurs on a smaller picture
        k = int(s // 3); h, w = a.shape[:2]; H, W = (h + k - 1) // k, (w + k - 1) // k; p = np.pad(a, ((0, H * k - h), (0, W * k - w), (0, 0)), 'edge').reshape(H, k, W, k, -1).mean((1, 3)); p = blur(p, s / k)
        y = np.clip((np.arange(h) + .5) / k - .5, 0, H - 1); x = np.clip((np.arange(w) + .5) / k - .5, 0, W - 1); y0 = y.astype(int); x0 = x.astype(int); y1 = np.minimum(y0 + 1, H - 1); x1 = np.minimum(x0 + 1, W - 1); fy = (y - y0)[:, None, None].astype(np.float32); fx = (x - x0)[None, :, None].astype(np.float32)
        return (p[y0][:, x0] * (1 - fx) + p[y0][:, x1] * fx) * (1 - fy) + (p[y1][:, x0] * (1 - fx) + p[y1][:, x1] * fx) * fy
    r = int(np.ceil(3 * s)); g = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); g = (g / g.sum()).astype(np.float32)
    for ax in (0, 1):
        q = np.pad(a, [(r, r) if i == ax else (0, 0) for i in range(3)], 'edge'); o = np.zeros_like(a)
        for i, v in enumerate(g): o += v * (q[i:i + a.shape[0]] if ax == 0 else q[:, i:i + a.shape[1]])
        a = o
    return a
def calm(a, aov, k=2, s=.55):
    """Noise only: neighbours of like normal, distance and tone share their light, which is first divided by the skin's own tone."""
    n, d, col = aov[..., :3], np.maximum(aov[..., 3:4], .01), aov[..., 4:7] + .02; x = a / col; v = np.log1p(x.mean(2, keepdims=True) * 30); v = blur(v, 1.2); num, den = x.copy(), np.ones_like(d); r = k
    for step in (1, 2):
        num, den = x.copy(), np.ones_like(d)
        for j in range(-r, r + 1):
            for i in range(-r, r + 1):
                if not (i or j): continue
                sh = (j * step, i * step); w = np.exp(-8 * (1 - np.clip((np.roll(n, sh, (0, 1)) * n).sum(2, keepdims=True), 0, 1)) - 60 * np.abs(np.roll(d, sh, (0, 1)) / d - 1) - ((np.roll(v, sh, (0, 1)) - v) / s) ** 2 - .18 * (i * i + j * j)); num += np.roll(x, sh, (0, 1)) * w; den += w
        x = num / den
    return x * col
def specks(a):
    """A lone pixel far above all its neighbours is chance and not light: held to 1.5 times the third brightest of the eight."""
    l = a.sum(2); n = np.sort(np.stack([np.roll(l, (j, i), (0, 1)) for j in (-1, 0, 1) for i in (-1, 0, 1) if i or j]), 0)[-3] * 1.5; return a * np.minimum(1, n / np.maximum(l, 1e-20))[..., None]
def kelvin(t):
    um = np.array([.62, .55, .465]); return (lambda b, c: b / c / (b[1] / c[1]))(1 / um ** 5 / (np.exp(14387.8 / um / t) - 1), 1 / um ** 5 / (np.exp(14387.8 / um / 6500) - 1))
def srgb(x): x = np.clip(x, 0, 1); return np.where(x < .0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - .055)
def film(x):                                                         # straight below mid grey, soft shoulder, colour leaves toward white
    m = x.max(2, keepdims=True); y = 1 - np.exp(-m * 1.15) ; y = y + .10 * y * (1 - y); c = x / np.maximum(m, 1e-9); w = np.clip(np.log2(np.maximum(m, 1) / 1.5) / 8, 0, 1); return y * (c * (1 - w) + w * np.array([1, .90, .66]))
def eye(p, stops=0., white=2000., clean=True, fix=None, toe=1.35, soft=.3):
    """stops are counted from a meter reading of the rock: its brightest tenth, melt left out, is put at a mid tone. fix: the same exposure for all frames of a clip."""
    a = load(p + '.f32'); aov = load(p + '.aov'); s = a.shape[1] / 1600; fog = aov[..., 8:11]; a = specks(a) if clean else a; a = (calm(a, aov, 1, soft) if clean else a) + fog; near = (aov[..., 3] < 40) & (aov[..., 4] > .055)
    a = np.minimum(a, 400); g = a * .93 + blur(a, 5 * s) * .035 + blur(a, 22 * s) * .02 + blur(a, 90 * s) * .015; g = g / kelvin(white); lum = g.mean(2); rock = lum[near] if near.sum() > 1000 else lum.ravel(); rock = rock[rock < 30 * np.median(rock)]; k = fix or .18 / max(float(np.percentile(rock, 75)), 1e-7); print('meter: x%.1f, %+.1f stops' % (k, np.log2(k) + stops)); g = g * k * 2 ** stops; g = g @ np.array([[.86, .02, .0], [.14, .93, .07], [0, .05, .93]]); g = np.maximum(g, 0); m = g.max(2, keepdims=True); g = g * np.minimum(1, (m / .3)) ** (toe - 1); return srgb(film(g))   # the toe of a film: shade goes down faster than light does
INF = np.array([[0, 0, 4], [31, 12, 72], [85, 15, 109], [136, 34, 106], [186, 54, 85], [227, 89, 51], [249, 140, 10], [249, 201, 50], [252, 255, 164]]) / 255.
def ramp(t): t = np.clip(t, 0, 1) * 8; i = np.minimum(t.astype(int), 7); f = (t - i)[..., None]; return INF[i] * (1 - f) + INF[i + 1] * f
def font(s, bold=False): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else ''), max(9, int(s)))
def heat(p):
    a = specks(specks(load(p + '.f32')))[..., 0]; k = 1.19104e8 / 2.3 ** 5; t = 14387.8 / 2.3 / np.log(k / np.maximum(a, 1e-12) + 1); f = lambda t: np.where(t < 500, .34 * (t - 480) / 20, np.where(t < 700, .34 + .33 * (t - 500) / 200, .67 + .33 * (t - 700) / 700)); im = ramp(f(t)); im = im + .0; return im, f
# keys of the sound view: what came back at each pitch
KEY = np.array([[.80, .30, .12], [.34, .50, .30], [.08, .30, .72]])
def sound(p, wide=24., tan=None, fov=58., gain=0., seed=1, c=385., old=1., span=42.):
    a = load(p + '.f32'); h, w = a.shape[:2]; f, m = specks(a[..., :3]), specks(a[..., 3:]); pix = 2 * np.tan(np.radians(fov / 2)) / w; out = []
    for b, hz in enumerate((400., 3000., 20000.)): s = 1.22 * c / hz / wide / pix / 2.35; out.append(blur(np.dstack([f[..., b], m[..., b]]), s))
    return tone(np.stack([o[..., 0] for o in out], 2), np.stack([o[..., 1] for o in out], 2) * old, gain, span)
def tone(front, mem, gain=0., span=42.):
    e = front * 14 + mem; e = e * np.array([.55, 1.0, 1.7]); L = e.sum(2, keepdims=True); db = 10 * np.log10(np.maximum(L * 10 ** (gain / 10), 1e-12)); y = np.clip((db + span) / span, 0, 1.15); hue = (e / np.maximum(L, 1e-20)) @ KEY; hue = hue / np.maximum(hue.max(2, keepdims=True), 1e-20); y = y ** 2.2; return srgb(np.clip(y * (hue * (1 - .55 * np.clip(y - .55, 0, 1)) + .55 * np.clip(y - .55, 0, 1)), 0, 1))
def key_sound(im, note='', span=42.):
    d = ImageDraw.Draw(im, 'RGBA'); w, h = im.size; s = max(w / 1600, .67); x, y = 24 * s, h - 118 * s; d.rectangle([x - 10 * s, y - 34 * s, x + 670 * s, h - 14 * s], fill=(0, 0, 0, 150)); d.text((x, y - 28 * s), 'HEARD, NOT SEEN: colour is a key, not light', fill=(225, 225, 225), font=font(15 * s, True))
    for i, (n, q) in enumerate((('400 Hz came back: far, large shapes', KEY[0]), ('3 kHz: middle distance, broken faces', KEY[1]), ('20 kHz: near, fine and smooth faces', KEY[2]))):
        c = tuple(int(255 * v) for v in srgb(q / q.max() * .8)); d.rectangle([x, y + i * 22 * s, x + 26 * s, y + (i * 22 + 15) * s], fill=c); d.text((x + 36 * s, y - 2 * s + i * 22 * s), n, fill=(215, 215, 215), font=font(13.5 * s))
    d.text((x + 370 * s, y - 2 * s), 'bright: a strong echo (%d dB shown)' % span, fill=(200, 200, 200), font=font(13.5 * s)); d.text((x + 370 * s, y + 20 * s), 'sharp band: echo arriving now', fill=(200, 200, 200), font=font(13.5 * s)); d.text((x + 370 * s, y + 42 * s), 'dim: memory; black: not heard yet', fill=(200, 200, 200), font=font(13.5 * s)); d.text((x, y + 68 * s), note, fill=(170, 170, 170), font=font(12.5 * s)); return im
def key_heat(im, f):
    d = ImageDraw.Draw(im, 'RGBA'); w, h = im.size; s = w / 1600; x, y, L = 24 * s, h - 60 * s, 420 * s; d.rectangle([x - 10 * s, y - 34 * s, x + L + 60 * s, h - 12 * s], fill=(0, 0, 0, 150)); d.text((x, y - 28 * s), 'HEAT at 2.3 um: a key to kelvin; lit rock reads warm', fill=(225, 225, 225), font=font(15 * s, True)); g = ramp(np.linspace(0, 1, int(L)))
    for i, c in enumerate(g): d.line([x + i, y, x + i, y + 14 * s], fill=tuple(int(255 * v) for v in c))
    for t in (483, 500, 600, 700, 1000, 1400): d.text((x + float(f(np.array(float(t)))) * L - 10 * s, y + 18 * s), str(t), fill=(210, 210, 210), font=font(12 * s))
    return im
def image(a): r = np.random.default_rng(1).random(a.shape) - .5; return Image.fromarray(np.clip(a * 255 + .5 + r, 0, 255).astype(np.uint8))
if __name__ == '__main__':
    p, o = sys.argv[1:3]; kv = dict(x.split('=') for x in sys.argv[3:]); note = kv.pop('note', ''); raw = kv.pop('raw', ''); label = kv.pop('key', '1') == '1'; kv = {k: float(v) for k, v in kv.items()}
    if p.endswith('.eye'): im = image(eye(p, clean=not raw, **kv))
    elif p.endswith('.heat'): a, f = heat(p); im = image(a); im = key_heat(im, f) if label else im
    else: im = image(sound(p, **kv)); im = key_sound(im, note, kv.get('span', 42.)) if label else im
    im.save(o); a = np.asarray(im).mean(2); print(o, im.size, 'mean', round(float(a.mean()), 1), 'median', float(np.median(a)))
