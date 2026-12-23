"""Pictures for cloud/object-speed-2-images: python sheets.py OUT few KIND HOW | light KIND TRUTH.npz | crowd | clip KIND | curves. Needs inputs.py's branches in .cache for the star field and film curve.
few: 1600 x 900 each: one ray a pixel; a ray for 4 and for 8 pixels with reuse; a plain picture with as many rays as the last; the third less the first, 3 and 30 times."""
import glob, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import few as F
from run import run, HERE
O = sys.argv[1]; os.makedirs(O + '/linear', exist_ok=True); Y = F.Y; GAIN = dict(disc=2.2, lit=1.6, hole=1.5, jet=2.6, shell=1.6)


def film(x, sh, white, g, stars): from_ = x + (stars * white * .6 * sh[..., None] if stars is not None else 0); y = g * from_ / white; l = (y @ Y)[..., None]; c = 1 - np.exp(-y); return np.clip(c + .25 * np.maximum(l - 1.5, 0) / (1 + l) * (1 - c), 0, 1)**(1 / 2.2)
def byte(a): return (a * 255 + np.random.default_rng(0).random(a.shape)).clip(0, 255).astype(np.uint8)
def sky(w, h):
    g = np.random.default_rng(5); b = np.zeros((h, w, 3)); n = 2600; x, y = g.integers(2, w - 2, n), g.integers(2, h - 2, n); m = g.random(n)**-.8 * .02; t = g.random(n)
    for i in range(n): c = m[i] * np.array([.7 + .6 * t[i], .95, 1.3 - .6 * t[i]]); b[y[i] - 1:y[i] + 2, x[i] - 1:x[i] + 2] += c * np.array([[.1, .3, .1], [.3, 1, .3], [.1, .3, .1]])[..., None]
    return np.minimum(b, 6)
def label(im, at, t): ImageDraw.Draw(im).text(at, t, fill=(225, 225, 225), font=ImageFont.load_default(size=22), stroke_width=2, stroke_fill=(0, 0, 0))
def big(k, how, n): F.W, F.H = 1600, 900; o, mk, fr = F.path(k, how, n); [f.update(cam=dict(f['cam'], w=1600, h=900, pix=f['cam']['pix'] / 2)) for f in fr]; return o, mk, fr


def few(k, how, n=13):
    o, mk, fr = big(k, how, n); w = F.ways(o, fr, [n - 1], blocks=((2, 2), (4, 2)), alone=False); r = run([w[x] for x in ('1', '4 reuse', '8 reuse', '8 plain')], mk); P = [F.grow(z['pic'][-1], 1600, 900) for z in r]; b = np.percentile((P[0][..., :3] @ Y)[P[0][..., :3] @ Y > 0], 90); s = sky(1600, 900); I = [film(p[..., :3], p[..., 3], b, GAIN[k], s) for p in P]; q = lambda a: a[..., :3] * GAIN[k] / b
    T = [byte(i) for i in I] + [np.clip(127.5 + 127.5 * m * .18 * (q(P[2]) - q(P[0])), 0, 255).astype(np.uint8) for m in (3, 30)]; im = Image.fromarray(np.concatenate([np.concatenate(T[i:i + 2], 1) for i in (0, 2, 4)]))
    for i, t in enumerate(('One ray a pixel', 'One ray for 4 pixels, last frames reused', 'One ray for 8 pixels, last frames reused (the default)', 'As many rays as the default, plain lower resolution', 'Default less one ray a pixel, exposed light, 3 times', 'The same, 30 times')): label(im, (20 + 1600 * (i % 2), 14 + 900 * (i // 2)), t)
    im.save(O + '/few_%s_%s.png' % (k, how)); np.savez_compressed(O + '/linear/few_%s_%s.npz' % (k, how), **{n: p.astype(np.float16) for n, p in zip(('one', 'four', 'eight', 'plain8'), P)}); print('sheet', k, how)


def light(k, truth):
    """The owner's renderer, this march before (what cloud/object-speed drew) and now."""
    z = np.load(truth); t, old, sh = [z[n].astype(float) for n in ('theirs', 'ours', 'shows')]; a = run([dict(cam=json.load(open(HERE + '/data/%s.json' % k))['cam'], objects=[dict(kind='layer')])], dict(discs=[k], jet=False, shells=[]))[0]; b = np.percentile((t @ Y)[t @ Y > 0], 90); s = sky(1600, 900); D = lambda x: np.clip(127.5 + 127.5 * 3 * .18 * GAIN[k] * (x - t) / b, 0, 255).astype(np.uint8)
    im = Image.fromarray(np.concatenate([np.concatenate([byte(film(t, sh[..., 0], b, GAIN[k], s)), byte(film(old, sh[..., 0], b, GAIN[k], s)), byte(film(a['light'], a['shows'][..., 1], b, GAIN[k], s))]), np.concatenate([np.full((900, 1600, 3), 20, np.uint8), D(old), D(a['light'])])], 1)); f = lambda x: '%.3f' % ((x @ Y).sum() / (t @ Y).sum())
    for i, x in enumerate(("The original renderer (compact-look-2), 9 rays a pixel", 'The shared march before: %s of its light' % f(old), 'The shared march now: %s of its light' % f(a['light']))): label(im, (20, 14 + 900 * i), x)
    for i in (1, 2): label(im, (1620, 14 + 900 * i), 'Less the original, 3 times')
    im.save(O + '/light_%s.png' % k); print('light', k, f(old), f(a['light']))


def crowd():
    A, B = np.load(HERE + '/.cache/crowd_cards.npy').astype(float), np.load(HERE + '/.cache/crowd_marched.npy').astype(float); b = np.percentile((B[..., :3] @ Y)[B[..., :3] @ Y > 1e-3], 90); s = sky(1512, 945) * .3; im = Image.fromarray(np.concatenate([byte(film(x[..., :3], x[..., 3], b, 1.5, s)) for x in (B, A)])).resize((3024, 3780), 0); label(im, (20, 14), '300 small objects, each marched (enlarged twice)'); label(im, (20, 1904), 'The same as cards in one draw'); im.save(O + '/crowd.png')


def clip(k, n=48):
    o, mk, fr = F.path(k, 'turn', n + 8); keep = list(range(8, n + 8)); a, b = [z['pic'] for z in run([dict(objects=[o], frames=fr, keep=keep, block=[1, 1], few=dict(reuse=False)), dict(objects=[o], frames=fr, keep=keep, block=[4, 2], every=4)], mk)]; w = np.percentile((a[0][..., :3] @ Y)[a[0][..., :3] @ Y > 0], 90); s = sky(800, 450); f = []
    for x, y in zip(a, b): im = Image.fromarray(np.concatenate([byte(film(p[..., :3], p[..., 3], w, GAIN[k], s)) for p in (x, y)], 1)); label(im, (12, 8), 'One ray a pixel'); label(im, (812, 8), 'One ray for 8 pixels, reused'); f.append(im)
    f[0].save(O + '/turning_%s.webp' % k, save_all=True, append_images=f[1:], duration=33, loop=0, quality=90, method=3); print('clip', k)


def curves():
    """Small multiples: error and fine detail against rays a pixel, for the moving views."""
    R = [json.loads(l) for l in open(HERE + '/.cache/curves.jsonl')]; P = [('disc', 'turn', 'Disc, turning'), ('hole', 'turn', 'Black hole, turning'), ('jet', 'fast', 'Jet, camera 60°/s'), ('shell', 'fast', 'Remnant, camera 60°/s')]; COL = dict(reuse='#257de0', alone='#f47230', plain='#00b894'); NAME = dict(reuse='edge-aware fill + last frames', alone='edge-aware fill, one frame', plain='plain lower resolution'); X = {4: 0, 8: 1, 16: 2}; h = []; W, H, L, T = 340, 230, 70, 120
    for r, (m, title, top, ticks) in enumerate((('error', 'Error (rms, share of the bright level)', .12, (0, .04, .08, .12)), ('sharp', 'Finest detail over the truth’s (1 is right)', 2, (0, .5, 1, 1.5, 2)))):
        for c, (k, how, n) in enumerate(P):
            x0, y0 = L + c * (W + 30), T + r * (H + 90); y = lambda v: y0 + H - H * min(v, top) / top; h.append(f'<text x="{x0}" y="{y0 - 14}" class="{"t" if r == 0 else "s"}">{n if r == 0 else ""}</text>' + (f'<text x="{x0 - 50}" y="{y0 - 36}" class="s">{title}</text>' if c == 0 else ''))
            for v in ticks: h.append(f'<line x1="{x0}" x2="{x0 + W}" y1="{y(v)}" y2="{y(v)}" stroke="{"#9a9890" if m == "sharp" and v == 1 else "#e4e2dc"}"/>' + (f'<text x="{x0 - 8}" y="{y(v) + 5}" class="s" text-anchor="end">{v:g}</text>' if c == 0 else ''))
            for N in X: h.append(f'<text x="{x0 + 40 + X[N] * 130}" y="{y0 + H + 22}" class="s" text-anchor="middle">{N}</text>')
            for w in ('plain', 'alone', 'reuse'):
                p = [(x0 + 40 + X[N] * 130, y(q[m]), q[m]) for N in X for q in R if q['kind'] == k and q['how'] == how and q['way'] == f'{N} {w}']; h.append(f'<polyline points="{" ".join("%g,%g" % a[:2] for a in p)}" fill="none" stroke="{COL[w]}" stroke-width="2"/>' + ''.join(f'<circle cx="{a}" cy="{b}" r="4.5" fill="{COL[w]}" stroke="#ffffff" stroke-width="2"/>' + (f'<text x="{a}" y="{b - 9}" class="s" text-anchor="middle">{"↑ %.1f" % v}</text>' if v > top else '') for a, b, v in p))
    lg = ''.join(f'<circle cx="{L + 8 + i * 300}" cy="56" r="5" fill="{COL[w]}"/><text x="{L + 20 + i * 300}" y="61" class="t">{NAME[w]}</text>' for i, w in enumerate(('reuse', 'alone', 'plain')))
    open(O + '/curves.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1560" height="800" viewBox="0 0 1560 800"><style>text{{font-family:sans-serif;fill:#191919;font-size:15px}}.s{{fill:#666666;font-size:13px}}.h{{font-size:19px;font-weight:600}}</style><rect width="1560" height="800" fill="#ffffff"/><text x="{L}" y="30" class="h">Fewer rays in motion: reuse keeps the detail that plain low resolution loses</text>{lg}{"".join(h)}<text x="{L}" y="785" class="s">Pixels a ray. Truth: one ray a pixel of the same moment.</text></svg>')
    js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1560,height:800},deviceScaleFactor:2});await p.goto('file://'+process.argv[1]);await p.screenshot({path:process.argv[2]});await b.close()})()"
    subprocess.run(['node', '-e', js, os.path.abspath(O + '/curves.svg'), O + '/curves.png'], check=True, env={**os.environ, 'NODE_PATH': subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()}); os.remove(O + '/curves.svg')


a = sys.argv[2:]; globals()[a[0]](*a[1:])
