"""Bodies into skies. A herd is a list of dict(kind, seed, x, y, z km, yaw, pitch, roll, size, glow, t, wind, fold, graft, guests); bodies of one record and pose are grown once and placed many times."""
import json, ctypes as ct
import numpy as np
import sky as K
from sky import SC, _L
def _b(s): return s.encode()
def axes(yaw, pitch=0., roll=0.):
    """Rows: the body's forward, left and up in east, north, up. yaw from north to east."""
    y, p, r = np.radians([yaw, pitch, roll]); f = np.array([np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), np.sin(p)]); l = np.cross([0, 0, 1.], f); l /= np.linalg.norm(l); u = np.cross(f, l); return np.stack([f, np.cos(r) * l + np.sin(r) * u, np.cos(r) * u - np.sin(r) * l])
def onto(n, spin):
    """Axes for a guest whose upright follows the skin."""
    n = n / max(np.linalg.norm(n), 1e-9); a = np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0]); a /= np.linalg.norm(a); b = np.cross(n, a); c, s = np.cos(spin), np.sin(spin); f = a * c + b * s; return np.stack([f, np.cross(n, f), n])
class Shapes:
    def __init__(s): s.want = {}; s.list = []
    def need(s, d): k = json.dumps([d['kind'], d.get('seed', 0), round(d.get('t', 0.), 4), d.get('wind', [0, 0]), d.get('fold', 0), d.get('gust', 1), d.get('graft'), d.get('fine', 1.)]); i = s.want.setdefault(k, len(s.want)); return i
    def grow(s):
        ask = [json.loads(k) for k in s.want]; o = K.node('body.ts', say=json.dumps([dict(kind=a[0], seed=a[1], t=a[2], wind=a[3], fold=a[4], gust=a[5], **({'graft': a[6]} if a[6] else {})) for a in ask])); L = _L(); s.info = []; f0 = 0; s.h = []; s.skins = []
        for a, b in zip(ask, o):
            t, p, u, n = _b(b['text']), _b(b['pose']), _b(b['puff']), _b(' '.join(b['names'])); h = L.shape_new(t, len(t), a[1] + 1, p, len(p), u, len(u), n, len(n), a[7]); z = np.zeros(9, np.float32); L.shape_size(h, SC._p(z)); s.h.append(h); s.info.append(dict(b, first=f0, reach=float(z[2]), low=z[3:6], high=z[6:9], points=int(z[0]), tris=int(z[1]))); s.skins += b['skins']; f0 += len(b['skins'])
        return s
class Herd:
    def __init__(s, sky, animals, near=None):
        S = Shapes(); idx = [S.need(a) for a in animals]; gi = {}
        for a in animals:
            for g in a.get('guests', []): gi[json.dumps(g)] = [S.need(dict(kind=g['kind'], seed=q, t=a.get('t', 0.), fine=.8)) for q in range(1, 1 + g.get('sorts', 4))]
        S.grow(); s.S = S; L = _L(); R = []
        for a, i in zip(animals, idx):
            q = S.info[i]; k = a.get('size', 1.) * q['size']; A = axes(a.get('yaw', 0.), a.get('pitch', 0.), a.get('roll', 0.)); p = np.array([a['x'], a['y'], a['z']], float); R.append([i, *p, *A.ravel(), k, q['first'], a.get('glow', 1.)])
            for g in a.get('guests', []):
                n = g['n']; o = np.zeros((n, 6), np.float32); m = L.shape_seats(S.h[i], q['names'].index(g['skin']), n, g.get('seed', 5), g.get('lo', 0.), g.get('hi', .3), SC._p(o)); r = np.random.default_rng(g.get('seed', 5)); js = gi[json.dumps(g)]
                for v in o[:m]: w = v[3:] / max(np.linalg.norm(v[3:]), 1e-9); j = js[int(r.integers(len(js)))]; e = S.info[j]; w = w if (w @ v[:3]) * 1. > -1e9 else -w; ax = onto(w, r.random() * 6.28) @ np.eye(3); R.append([j, *(p + (v[:3] @ A) * k / 1e3), *(ax @ A).ravel(), e['size'] * g.get('size', 1.) * (.45 + 1.1 * r.random()**2), e['first'], a.get('glow', 1.)])
        R = np.ascontiguousarray(np.array(R, float)); mid = np.array(near[:3], float) if near is not None else np.median(R[:, 1:4], 0); st = np.ascontiguousarray(np.array(S.skins, np.float32)); hs = (ct.c_void_p * len(S.h))(*S.h); s.sky = sky; s.ones = R; s.h = L.herd_new(sky.h, len(S.h), hs, len(S.skins), SC._p(st), len(R), SC._p(R), SC._p(np.ascontiguousarray(mid)))
    def __del__(s):
        if getattr(s, 'h', None): _L().herd_free(s.h); s.h = None
def words(img, lines, xy=(14, 10), size=20, fill=(235, 235, 230)):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(img) if isinstance(img, np.ndarray) else img; d = ImageDraw.Draw(im)
    try: ft = ImageFont.truetype('DejaVuSans.ttf', size)
    except OSError: ft = ImageFont.load_default(size)
    for i, t in enumerate(lines): d.text((xy[0] + 1, xy[1] + 1 + i * (size + 5)), t, font=ft, fill=(0, 0, 0)); d.text((xy[0], xy[1] + i * (size + 5)), t, font=ft, fill=fill)
    return im
u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype('u1')
