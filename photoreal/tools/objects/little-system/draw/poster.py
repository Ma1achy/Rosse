"""poster.py OUT.png : the system to scale. Upper part: every body at one scale, the star as the limb it is. Lower part: every orbit at one scale, seen from above, with today's places.
Portraits are drawn by orb at the size each needs, then set side by side; the star's limb darkens by the usual law. Needs ./n draw/table.ts > out/system.json"""
import json, subprocess, sys, os, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); from prints import show, read, font
W, H = 3840, 2160; S = json.load(open(here + '/../out/system.json')); km = 150.0  # km a pixel in the upper part
EV = dict(crisp=1.6, crumb=2.0, nearly=1.5, elbow=1.9, also=2.0, lump=1.7, regret=2.2, further=1.4, here=1.0, bath=1.0, slip=.4, enough=.2, goodness=.7, second=.8, ouch=.9, pip=.6); LON = dict(nearly=-30, second=-120, here=-30, further=-20, bath=10, ouch=0, enough=10, goodness=-30, crisp=40, regret=20)
os.makedirs(here + '/../out/post', exist_ok=True)
def disc(id, d):
    n = max(8, int(round(d * 1.25 / 2) * 2)); big = max(n, 96); f = f'{here}/../out/post/{id}-{n}.f32'
    if not os.path.exists(f): subprocess.run([here + '/target/release/little-draw', 'orb', f, f'id={id}', 'phase=42', 'sunup=10', f'lon={LON.get(id, 0)}', 'lat=8', f'w={big}', f'h={big}', f'spp={24 if big < 300 else 10}', 'bounces=0', 'stars=0'], stderr=subprocess.DEVNULL)
    a = read(f); im, _ = show(a, [f'ev={EV[id]}', 'label=0', 'grain=0', 'halation=0', 'glare=0']); return im.resize((n, n), Image.LANCZOS)
im = Image.new('RGB', (W, H), (6, 7, 10)); q = ImageDraw.Draw(im); by = {s['id']: s for s in S}; mid = 640
# the star: only its edge fits
R = by['lamp']['R'] / 1000 / km; yy, xx = np.mgrid[0:1240, 0:900]; cx = 330 - R; r = np.sqrt((xx - cx) ** 2 + (yy - mid) ** 2) / R; mu = np.sqrt(np.maximum(0, 1 - r * r)); lim = np.clip((1240 - yy) / 420, 0, 1)[..., None] ** 1.5 * (r < 1)[..., None] * (np.array([.30, .22, .10]) + np.array([.70, .78, .90]) * mu[..., None] ** np.array([.55, .7, .95])) ; col = lim * np.array([1.0, .93, .80]); glow = np.exp(-np.maximum(0, (r - 1) * R) / 26)[..., None] * .35 * (r >= 1)[..., None] * np.clip((1240 - yy) / 420, 0, 1)[..., None] ** 1.5 * np.array([1, .75, .4]); base = np.asarray(im.crop((0, 0, 900, 1240))).astype(float) / 255; im.paste(Image.fromarray((np.clip(base + (col + glow) ** .9, 0, 1) * 255).astype('uint8')), (0, 0))
order = [('crisp', []), ('regret', ['crumb']), ('here', ['nearly', 'second']), ('further', ['elbow']), ('also', []), ('goodness', ['bath', 'slip', 'ouch', 'lump', 'pip']), ('enough', [])]; X = dict(crisp=560, regret=760, here=1010, further=1250, also=1440, goodness=2130, enough=2870)
jobs = [(i, 2 * by[i]['R'] / 1000 / km) for i in by if i != 'lamp']
with ThreadPoolExecutor(4) as ex: D = dict(zip([j[0] for j in jobs], ex.map(lambda j: disc(*j), jobs)))
def put(id, x, y): d = D[id]; box = (int(x - d.width / 2), int(y - d.height / 2)); im.paste(Image.fromarray(np.maximum(np.asarray(im.crop((*box, box[0] + d.width, box[1] + d.height))), np.asarray(d))), box)
grey, dim = (214, 212, 204), (140, 142, 146)
def word(x, y, t, n, c=grey, mid=True): q.text((x - (q.textlength(t, font(n)) / 2 if mid else 0), y), t, fill=c, font=font(n))
for p, ms in order:
    x = X[p]; r = by[p]['R'] / 1000 / km; put(p, x, mid); word(x, mid + r + 26, by[p]['name'], 30); word(x, mid + r + 66, f"{2 * by[p]['R'] / 1e3:,.0f} km".replace(',', ' '), 21, dim)
    if p == 'goodness':
        for i, m in enumerate(ms): xx = 2130 - 330 + 165 * i; put(m, xx, 1225); word(xx, 1225 + 58, by[m]['name'], 25); word(xx, 1225 + 90, f"{2 * by[m]['R'] / 1e3:,.0f} km".replace(',', ' '), 18, dim)
    else:
        y = mid - r - 90
        for m in ms: put(m, x, y); word(x + by[m]['R'] / 1000 / km + 14, y - 14, by[m]['name'], 22, grey, False); y -= 74
word(480, 60, 'The little system, to scale', 54, grey, False); word(480, 130, f'above: every body at one scale, {km:.0f} km to a pixel. Of Big Lamp only the edge fits: at this scale it is {2 * R / W:.1f} times as wide as the picture', 24, dim, False)
# orbits from above
ox, oy, au = 3060, 1665, 1.495978707e11; k = 58.0; P = lambda s, a: (lambda e, sa, w, r: (ox + np.cos(a + w) * r * k, oy - np.sin(a + w) * r * k))(s['e'], s['a'] / au, np.radians(s['node'] + s['peri']), s['a'] / au * (1 - s['e'] ** 2) / (1 + s['e'] * np.cos(a)))
word(120, 1440, 'below, right: the ways of the seven worlds, all at one scale; the widest is 13 times as wide as Here is far from the star', 24, dim, False)
for s in S:
    if s['parent'] != 'lamp': continue
    a = np.linspace(0, 2 * np.pi, 720); x, y = P(s, a); q.line(list(zip(x, y)), fill=(74, 82, 96), width=2)
    M = np.radians(s['mean']); E = M
    for _ in range(40): E = M + s['e'] * np.sin(E)
    nu = 2 * np.arctan2(np.sqrt(1 + s['e']) * np.sin(E / 2), np.sqrt(1 - s['e']) * np.cos(E / 2)); x, y = P(s, nu); c = tuple(int(v) for v in np.asarray(D[s['id']]).reshape(-1, 3).max(0)); q.ellipse((x - 6, y - 6, x + 6, y + 6), fill=c)
    if s['a'] / au > 1.4 : word(x + 14, y - 13, s['name'], 22, grey, False)
q.ellipse((ox - 3, oy - 3, ox + 3, oy + 3), fill=(255, 240, 200))
# distances along a line, moons of two worlds
word(120, 1500, 'distances from Big Lamp at one scale, Here = 1: light needs 8 min 19 s to Here, 55 min to Enough at its mean', 24, dim, False); L = 2050; xx = lambda a: 120 + a / au / 6.9 * L; q.line((120, 1590, 120 + L, 1590), fill=(74, 82, 96), width=2); q.ellipse((117, 1587, 123, 1593), fill=(255, 240, 200))
for i, s in enumerate(x for x in S if x['parent'] == 'lamp'): x = xx(s['a']); q.line((x, 1580, x, 1600), fill=grey, width=2); dy = 0 if i % 2 == 0 else 34; word(x, 1610 + dy, f"{s['name']} {s['a'] / au:.2f}", 21)
def moons(p, y, km_px, note):
    word(120, y - 58, note, 24, dim, False); r = by[p]['R'] / 1000 / km_px; q.pieslice((120 - r, y - r, 120 + r, y + r), -90, 90, fill=tuple(int(v) for v in np.asarray(D[p]).reshape(-1, 3).max(0))); q.line((120, y, 120 + L, y), fill=(74, 82, 96), width=1)
    for i, s in enumerate(x for x in S if x['parent'] == p): x = 120 + s['a'] / 1000 / km_px; r = max(1.5, s['R'] / 1000 / km_px); q.ellipse((x - r, y - r, x + r, y + r), fill=grey); word(x, y + 20 + (0 if i % 2 == 0 else 30), f"{s['name']} {s['a'] / 1e6:,.0f}".replace(',', ' '), 20)
moons('here', 1790, 330, 'Here and its two moons: sizes and distances at one scale; thousands of km'); moons('goodness', 1990, 2900, 'Goodness and its five: sizes and distances at one scale; thousands of km')
word(W - 330, H - 50, 'offline drawing', 24, dim, False); im.save(sys.argv[1])
