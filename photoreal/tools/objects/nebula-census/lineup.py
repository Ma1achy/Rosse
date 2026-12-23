"""One true scale from a small region to a giant one, a remnant and planetary nebulae beside them: python lineup.py RENDER SCENE.bin TMP OUT.png [PX_PC]"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from picture import colours, develop, frame, font
exe, scene, tmp, out = sys.argv[1:5]; px = float(sys.argv[5]) if len(sys.argv) > 5 else .22
d = np.fromfile(scene, 'f4'); h = d[16624:16640]; o = 16640 + int(h[0] * h[1] * 5); r = d[o:o + int(h[3]) * 16].reshape(-1, 16); o += len(r) * 16 + int(h[4]) * 5 + int(h[5]) * 5
sh = d[o:o + int(h[6]) * 9].reshape(-1, 9); pn = d[o + len(sh) * 9:][:int(h[7]) * 7].reshape(-1, 7)
def pick(R, age, L): return r[np.argmin(abs(np.log(r[:, 3] / R)) + .5 * abs(np.log(np.maximum(r[:, 5], .1) / age)) + .3 * abs(np.log(r[:, 4] / L)))]
want = [(1.6, .4, .3, 'small and young'), (4.5, .8, 3, 'Orion-like'), (11, 1.5, 25, 'Rosette-like'), (24, 2.5, 60, 'large'), (45, 2.5, 500, 'giant')]
items = [(*pick(a, b, c)[[0, 1, 3, 4, 5]], n) for a, b, c, n in want]; old = sh[sh[:, 3] == 0]; s = old[np.argmin(abs(old[:, 4] - 21) - 4 * np.log10(np.maximum(old[:, 5], 1e-6)))]
items += [(s[0], s[1], s[4], s[5], None, 'supernova remnant')]; H = 1000; W = [max(170, int(2 * (1.9 if i < 5 else 1.35) * x[2] / px)) for i, x in enumerate(items)]; ims = []
for kind in ('lines', 'visible'):
    row = []
    for i, (x, w) in enumerate(zip(items, W)):
        f = f'{tmp}/line-{i}.f32'
        if kind == 'lines': subprocess.run([exe, scene, f, str(2 * w), str(2 * H // 2), str(px / 2), str(x[0]), str(x[1]), '0', '80'], check=True, stderr=subprocess.DEVNULL)
        a = colours(frame(f, 2 * w, H, 2), kind); g = np.sort(a.mean(-1).ravel()); e = .8 / g[int(len(g) * (1 - min(.02, .25 * 3.14 * (x[2] / px) ** 2 / len(g))))] if kind == 'lines' else .4 / np.median(g)
        im = Image.fromarray(develop(a, e)); t = ImageDraw.Draw(im); lab = [x[5], f'{2 * x[2]:.0f} pc across' + (f', {x[4]:.1f} Myr' if x[4] else ''), f'H-alpha {float(x[3]) * 1e36:.0e} erg/s']
        if kind == 'lines':
            for k, l in enumerate(lab): t.text((8, 8 + 20 * k), l, fill=(235, 235, 235), font=font(15 if w > 230 else 11))
        row.append(im)
    ims.append(row)
T = sum(W) + 6 * (len(W) - 1); sheet = Image.new('RGB', (T, H + 6 + 90), (12, 12, 12)); x = 0
for i, w in enumerate(W): sheet.paste(ims[0][i], (x, 0)); sheet.paste(ims[1][i], (x, H // 2 + 6)); x += w + 6
t = ImageDraw.Draw(sheet); n = int(50 / px); t.rectangle((20, H + 60, 20 + n, H + 64), fill=(235, 235, 235)); t.text((20, H + 32), '50 pc, the same everywhere', fill=(235, 235, 235), font=font(18))
t.text((n + 330, H + 32), f'Planetary nebulae at this scale (median {2 * np.median(pn[:, 3]):.2f} pc across):', fill=(235, 235, 235), font=font(18)); big = pn[np.argsort(-pn[:, 5])][:14]
for i, q in enumerate(big): R = max(1, q[3] / px); X = n + 1050 + 34 * i; t.ellipse((X - R, H + 44 - R, X + R, H + 44 + R), outline=(120, 220, 200), fill=(60, 140, 130))
sheet.save(out); print(out, sheet.size, [round(float(x[2]), 1) for x in items])
