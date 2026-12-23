"""Backgrounds in which wrong bending is obvious, cameras, and the exact lines and error maps on top.

A sky is a function of a unit direction. `F` is the sky's own frame, rows (ax, right, up): ax points from the
camera to the lens and on, so grid zero is dead behind the lens. All colours are display values, 0 to 1.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PIX = math.radians(60) / 3024                       # one pixel: 60 degrees across 3024
BG = np.array([0.055, 0.06, 0.075])
RED, GREEN, BLUE, YELLOW = np.array([[.86, .22, .20], [.15, .62, .30], [.20, .42, .90], [.93, .76, .16]])


def font(px, bold=True):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else ''), px)
    except OSError: return ImageFont.load_default(px)


# ---- cameras ---------------------------------------------------------------------------------------
def basis(look, up=(0, 0, 1)):
    f = np.asarray(look, float); f = f / np.linalg.norm(f)
    u = np.asarray(up, float)
    if np.linalg.norm(np.cross(f, u)) < 1e-6: u = np.array([1.0, 0, 0])
    r = np.cross(f, u); r /= np.linalg.norm(r); return np.stack([f, r, np.cross(r, f)])


def view(B, fov, w, h, ss=1):
    """Flat picture, fov degrees across: (h*ss, w*ss, 3) unit directions, right = B[1], up = B[2]."""
    p = 2 * math.tan(math.radians(fov) / 2) / w
    x = ((np.arange(w * ss) + .5) / ss - w / 2) * p; y = (h / 2 - (np.arange(h * ss) + .5) / ss) * p
    d = B[0] + x[None, :, None] * B[1] + y[:, None, None] * B[2]; return d / np.linalg.norm(d, axis=-1, keepdims=True)


def allsky(B, w, ss=1):
    """Whole sky, 360 x 180 degrees, B[0] in the middle."""
    h = w // 2; x = ((np.arange(w * ss) + .5) / ss / w - .5) * 2 * np.pi; y = (.5 - (np.arange(h * ss) + .5) / ss / h) * np.pi
    return np.cos(y)[:, None, None] * (np.cos(x)[None, :, None] * B[0] + np.sin(x)[None, :, None] * B[1]) + np.sin(y)[:, None, None] * B[2]


def shrink(im, ss): h, w = im.shape[0] // ss, im.shape[1] // ss; return im.reshape(h, ss, w, ss, -1).mean((1, 3))


# ---- skies -----------------------------------------------------------------------------------------
def coords(d, F):
    """longitude to the right, latitude up (degrees; zero = behind the lens), angle from the axis."""
    a, r, u = d @ F[0], d @ F[1], d @ F[2]
    return np.degrees(np.arctan2(r, a)), np.degrees(np.arcsin(np.clip(u, -1, 1))), np.degrees(np.arctan2(np.hypot(r, u), a))


def _bar(x, step, half): x = np.abs(x / step - np.round(x / step)) * step; return x < half


def grid(d, F, step=10.0, half=.45):
    """Latitude and longitude. Right half of the sky warm, left cool; above bright, below dark: every tile
    says which quarter it is from. The two zero lines are white."""
    lo, la, _ = coords(d, F); c = np.zeros(d.shape)
    c[:] = np.where((lo > 0)[..., None], [.40, .16, .10], [.08, .20, .42]); c *= np.where(la > 0, 1.25, .62)[..., None]
    c[((np.floor(lo / step) + np.floor(la / step)) % 2 == 0)] *= .72
    wl = half / np.maximum(np.cos(np.radians(la)), .08)
    c[_bar(la, step, half) | (_bar(lo, step, wl) & (np.abs(la) < 89))] = [.80, .80, .78]
    c[(np.abs(la) < half * 1.7) | ((np.abs(lo) < wl * 1.7))] = [1, 1, 1]; return c


def checker(d, F, step=10.0):
    lo, la, _ = coords(d, F); k = (np.floor(lo / step) + np.floor(la / step)) % 2; return np.repeat((k * .92 + .03)[..., None], 3, -1)


def quarters(d, F, step=10.0):
    """Upper right red, upper left blue, lower left yellow, lower right green, with a faint grid."""
    lo, la, _ = coords(d, F); r, u = d @ F[1] > 0, d @ F[2] > 0; c = np.empty(d.shape)
    c[r & u] = RED; c[~r & u] = BLUE; c[~r & ~u] = YELLOW; c[r & ~u] = GREEN
    c[_bar(la, step, .25) | _bar(lo, step, .25)] *= .55; return c


ORDER = np.array([[1, 1, 1], [.98, .80, .25], [.95, .52, .20], [.85, .25, .30], [.62, .22, .55], [.35, .28, .72], [.20, .45, .80], [.15, .60, .65], [.18, .55, .35], [.35, .42, .20], [.32, .28, .24], [.16, .16, .17]])


def rings(d, F, step=15.0):
    """Colour by angle from the axis, 15 degrees a ring: white dead behind the lens, dark dead behind the camera."""
    t = coords(d, F)[2]; c = ORDER[np.minimum((t / step).astype(int), 11)].copy(); c[_bar(t, step, .2)] *= .35; return c


_TX = {}
def letters(d, F, size=22.0):
    """A poster with writing, `size` degrees across for each letter, on a photograph-like shaded ground."""
    if 'a' not in _TX:
        im = Image.new('RGB', (2400, 1200), (96, 122, 150)); g = ImageDraw.Draw(im)
        for y in range(1200): g.line([0, y, 2400, y], fill=(int(70 + 120 * y / 1200), int(105 + 50 * y / 1200), int(165 - 90 * y / 1200)))
        rng = np.random.default_rng(3)
        for _ in range(70):
            x, y, r = rng.integers(0, 2400), rng.integers(0, 1200), rng.integers(12, 70); s = rng.integers(20, 90)
            g.ellipse([x - r, y - r, x + r, y + r], fill=(int(60 + s), int(90 + s * .6), int(70 + s * .3)))
        f = font(180); rows = ['ABCDEFGHJKLM', 'NPQRSTUVWXYZ', 'abcdefghjkmn', 'pqrstuvwxy27', '345RFGLP6789']
        for j, r in enumerate(rows):
            for i, q in enumerate(r): g.text((i * 200 + 100, j * 240 + 120), q, font=f, fill=(250, 246, 235), anchor='mm', stroke_width=5, stroke_fill=(20, 22, 30))
        _TX['a'] = np.asarray(im, float) / 255
    t = _TX['a']; lo, la, _ = coords(d, F); s = 200 / size
    x = (lo * s + 1200) % 2400; y = np.clip(600 - la * s, 0, 1199); return t[y.astype(int), x.astype(int)]


SKIES = dict(grid=grid, checker=checker, quarters=quarters, rings=rings, letters=letters)


def paint(fn, d, st, F, ss, **k): c = fn(d, F, **k); c[st != 0] = 0; return shrink(c, ss)


# ---- exact lines ------------------------------------------------------------------------------------
def _dist(f, wrap=None):
    """Distance in pixels to the nearest whole value of f."""
    gy = np.zeros_like(f); gx = np.zeros_like(f)
    dx = f[:, 2:] - f[:, :-2]; dy = f[2:] - f[:-2]
    if wrap: dx -= wrap * np.round(dx / wrap); dy -= wrap * np.round(dy / wrap)
    gx[:, 1:-1] = dx / 2; gy[1:-1] = dy / 2; g = np.hypot(gx, gy)
    return np.abs(f - np.round(f)) / np.maximum(g, 1e-9), g


def exact_lines(im, D, st, F, step=10.0, polar=None, colour=(0.1, 1.0, 0.95), width=.7):
    """Draw the truth's grid lines (or rings of `polar` degrees) as thin lines over the picture im."""
    lo, la, t = coords(D, F); a = np.zeros(st.shape)
    for f, wr in ([(t / polar, None)] if polar else [(la / step, None), (lo / step, 360 / step)]):
        d, g = _dist(f, wr); q = np.clip(width + .5 - d, 0, 1); q[g > .5] = 0
        if wr: q[np.abs(la) > 89] = 0
        a = np.maximum(a, q)
    bad = st != 0; e = np.zeros_like(bad); e[1:-1, 1:-1] = bad[:-2, 1:-1] | bad[2:, 1:-1] | bad[1:-1, :-2] | bad[1:-1, 2:]
    a[bad | e] = 0; return im * (1 - a[..., None]) + np.array(colour) * a[..., None]


def polyline(im, xy, colour, width=1.4):
    """Closed curve in picture coordinates, drawn at 4x and reduced."""
    h, w, _ = im.shape; m = Image.new('L', (w * 3, h * 3), 0); g = ImageDraw.Draw(m); seg = []
    for x, y in xy:
        if np.isfinite(x) and abs(x) < 1e5 and abs(y) < 1e5: seg.append((x * 3, y * 3))
        else:
            if len(seg) > 1: g.line(seg, fill=255, width=int(width * 3))
            seg = []
    if len(seg) > 1: g.line(seg, fill=255, width=int(width * 3))
    a = np.asarray(m.resize((w, h), Image.BOX), float)[..., None] / 255; return im * (1 - a) + np.array(colour) * a


def to_view(d, B, fov, w, h):
    c = d @ B.T; p = 2 * math.tan(math.radians(fov) / 2) / w
    with np.errstate(all='ignore'): return np.where((c[:, 0] > 1e-6)[:, None], np.stack([w / 2 + c[:, 1] / c[:, 0] / p, h / 2 - c[:, 2] / c[:, 0] / p], 1), np.nan)


def to_allsky(d, B, w):
    c = d @ B.T; x = (np.arctan2(c[:, 1], c[:, 0]) / 2 / np.pi + .5) * w; y = (.5 - np.arcsin(np.clip(c[:, 2], -1, 1)) / np.pi) * w / 2
    j = np.nonzero(np.abs(np.diff(x)) > w / 2)[0]; return np.insert(np.stack([x, y], 1), j + 1, np.nan, axis=0)


# ---- errors ----------------------------------------------------------------------------------------
def angle(A, B): return 2 * np.arcsin(np.clip(np.linalg.norm(A - B, axis=-1) / 2, 0, 1))


def stretch(D, V):
    """Largest and smallest stretch d(sky)/d(screen) of the map screen direction V -> sky direction D."""
    def dif(A, ax): return np.gradient(A, axis=ax)
    Dx, Dy, Vx, Vy = dif(D, 1), dif(D, 0), dif(V, 1), dif(V, 0)
    e1 = Vx / np.linalg.norm(Vx, axis=-1, keepdims=True); s = (Vy * e1).sum(-1, keepdims=True); e2 = Vy - s * e1; n2 = np.linalg.norm(e2, axis=-1, keepdims=True); n1 = np.linalg.norm(Vx, axis=-1, keepdims=True)
    A = Dx / n1; C = (Dy - s / n1 * Dx) / n2
    E, G, K = (A * A).sum(-1), (C * C).sum(-1), (A * C).sum(-1); q = np.sqrt((E - G) ** 2 / 4 + K * K); return np.sqrt((E + G) / 2 + q), np.sqrt(np.maximum((E + G) / 2 - q, 0))


# one hue, light = small error on the dark ground; contours carry the decision levels
RAMP = np.array([[.07, .08, .10], [.05, .16, .30], [.06, .27, .52], [.15, .42, .78], [.42, .65, .93], [.78, .89, .99]])
LEVELS = [(1e-3, (.45, .50, .55)), (1e-2, (.95, .95, .95)), (1e-1, (.95, .70, .10)), (1.0, (.92, .28, .22))]


def error_map(e, bad, wrong, lo=1e-6, hi=1.0):
    """e: error in pixels. bad: captured in both. wrong: ours and truth disagree on capture (magenta)."""
    x = np.clip((np.log10(np.maximum(e, 1e-30)) - math.log10(lo)) / math.log10(hi / lo), 0, 1) * (len(RAMP) - 1); i = np.minimum(x.astype(int), len(RAMP) - 2); f = (x - i)[..., None]
    c = RAMP[i] * (1 - f) + RAMP[i + 1] * f
    for lv, col in LEVELS:
        m = e > lv; m = m & ~bad; g = np.zeros_like(m)
        g[1:-1, 1:-1] = m[1:-1, 1:-1] & ~(m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]); c[g & ~bad] = col
    c[bad] = 0; c[wrong] = [1, 0, 1]; return c


def key(im, lo=1e-6, hi=1.0):
    """Colour key in the lower left corner."""
    h, w, _ = im.shape; a = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)); g = ImageDraw.Draw(a); f = font(17, False)
    x0, y0, W = 34, h - 62, 420; g.rectangle([x0 - 26, y0 - 26, x0 + W + 40, y0 + 52], fill=(14, 15, 19))
    n = int(round(math.log10(hi / lo)))
    for i in range(W):
        x = i / W * (len(RAMP) - 1); k = min(int(x), len(RAMP) - 2); c = RAMP[k] * (1 - x + k) + RAMP[k + 1] * (x - k); g.line([x0 + i, y0, x0 + i, y0 + 12], fill=tuple(int(v * 255) for v in c))
    for i in range(n + 1): g.text((x0 + W * i / n, y0 + 16), '%g' % (lo * 10 ** i), font=f, fill=(200, 202, 206), anchor='ma')
    g.text((x0, y0 - 22), 'pixels', font=f, fill=(200, 202, 206)); x = x0 + 75
    for lv, col in LEVELS: g.line([x, y0 - 12, x + 22, y0 - 12], fill=tuple(int(v * 255) for v in col), width=3); g.text((x + 27, y0 - 22), '%g' % lv, font=f, fill=(200, 202, 206)); x += 88
    return np.asarray(a, float) / 255


# ---- sheets ----------------------------------------------------------------------------------------
def label(im, title, sub=''):
    h, w, _ = im.shape; s = [t for t in sub.split('\n') if t]; H = 36 + 23 * len(s) + 6
    o = Image.new('RGB', (w, h + H), (20, 21, 25)); o.paste(Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)), (0, H)); g = ImageDraw.Draw(o)
    g.text((12, 6), title, font=font(21), fill=(240, 240, 238))
    for i, t in enumerate(s): g.text((12, 35 + 23 * i), t, font=font(16, False), fill=(178, 180, 184))
    return np.asarray(o)


def sheet(fn, rows, gap=8):
    rs = []
    for r in rows:
        H = max(c.shape[0] for c in r); r = [np.pad(c, ((0, H - c.shape[0]), (0, 0), (0, 0)), constant_values=20) for c in r]
        rs.append(np.hstack(sum([[c, np.zeros((H, gap, 3), np.uint8)] for c in r], [])[:-1]))
    W = max(r.shape[1] for r in rs); rs = [np.pad(r, ((0, gap), (0, W - r.shape[1]), (0, 0))) for r in rs]
    a = np.vstack(rs)[:-gap]; Image.fromarray(a).save(fn); print(fn, a.shape, flush=True)
