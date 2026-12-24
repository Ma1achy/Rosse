"""python region_map.py width: a slab of the stand-in star field, one outbreak at four years. A chart, not a view: marks show state, not brightness."""
import json, subprocess, sys, os
import numpy as np; from PIL import Image, ImageDraw
from scenes_cell import font, OUT, HERE
YEARS = (3000, 4200, 5500, 9000); BLUE, ORANGE, AQUA, INK, DIM, BACK = '#338ced', '#e76624', '#00a888', (225, 225, 222), (150, 150, 146), (18, 18, 18)
w = int(sys.argv[1]); S = 2; W = w * S; r = json.loads(subprocess.run(['node', os.path.join(HERE, 'region.ts'), '4', '9', *map(str, YEARS)], capture_output=True, text=True, check=True).stdout); st = {s['id']: s for s in r['stars']}; slab = [s for s in r['stars'] if abs(s['p'][2]) < 7]; top = int(W * .062); foot = int(W * .040); z = W // 4; im = Image.new('RGB', (W, z + top + foot), BACK); d = ImageDraw.Draw(im); o = st[r['origin']]['p']; k = z * .478 / 60; f = W / 1600
d.text((16 * f, 12 * f), 'One outbreak crossing a region 120 parsecs wide', fill=INK, font=font(21 * f)); d.text((16 * f, 42 * f), f"slab 14 parsecs thick, {len(slab):,} stars; the {sum(s['host'] for s in slab)} on which a cell can float and find carbon are drawn larger. Star field is a stand-in.", fill=DIM, font=font(13 * f)); g = np.random.default_rng(1)
for i, y in enumerate(YEARS):
    cx, cy = z * i + z / 2, top + z / 2; at = lambda p: (cx + p[0] * k, cy - p[1] * k); inf = [s for s in slab if s['t0'] is not None and s['t0'] <= y]
    for s in slab:
        if not s['host']: x, q = at(s['p']); d.point((x, q), fill=(74, 74, 72)); d.point((x + 1, q), fill=(74, 74, 72))
    for s in inf:                                                                   # the last voyages, 400 years
        if s['from'] >= 0 and y - s['t0'] < 400: a, b = at(st[s['from']]['p']), at(s['p']); d.line([*a, *b], fill=(112, 96, 80), width=max(1, int(f * .8)))
    for s in slab:
        if not s['host']: continue
        x, q = at(s['p']); a = s['at'][i]; c = {'none': None, 'early': BLUE, 'bloom': ORANGE, 'collapse': AQUA}[a['stage']]; m = (2.0 if c is None else 3.4) * f
        if c is None and s['t0'] is not None and s['t0'] <= y: m *= 1.35; d.ellipse([x - m, q - m, x + m, q + m], outline=(168, 166, 160), width=max(1, int(f)))
        elif c is None: d.ellipse([x - m, q - m, x + m, q + m], fill=(168, 166, 160))
        elif a['stage'] == 'early': d.ellipse([x - m, q - m, x + m, q + m], fill=c, outline=BACK, width=int(f))
        elif a['stage'] == 'bloom': m *= 1.15; d.polygon([(x, q - m * 1.2), (x + m * 1.2, q), (x, q + m * 1.2), (x - m * 1.2, q)], fill=c, outline=BACK)
        else: d.rectangle([x - m * .9, q - m * .9, x + m * .9, q + m * .9], fill=c, outline=BACK, width=int(f))
    for q in r['seeded']:
        s = st[q['star']]
        if q['year'] <= y and abs(s['p'][2]) < 7: x, v = at(s['p']); m = 9 * f; d.ellipse([x - m, v - m, x + m, v + m], outline=INK, width=max(1, int(1.4 * f)))
    # the front: how far the farthest tenth has come in each direction
    al = inf; rel = np.array([s['p'] for s in al]) - o; an = np.arctan2(rel[:, 1], rel[:, 0]); rad = np.hypot(rel[:, 0], rel[:, 1]); x, q = at(o); R = np.quantile(rad, .97) * k
    if R < 57 * k: d.ellipse([x - R, q - R, x + R, q + R], outline=(120, 120, 116), width=max(1, int(f))) 
    d.text((z * i + 14 * f, top + 6 * f), f'year {y:,}', fill=INK, font=font(17 * f)); d.text((z * i + 14 * f, top + 28 * f), f'{len(inf)} reached', fill=DIM, font=font(13 * f))
    if i: d.line([z * i, top, z * i, top + z], fill=(48, 48, 46), width=int(f))
y = top + z + foot * .45; x = 16 * f
for kind, name in (('c', 'early'), ('b', 'bloom'), ('s', 'collapse'), ('n', 'not reached'), ('h', 'over: carbon spent'), ('o', 'a seeded world'), ('l', 'voyages, last 400 years'), ('f', 'front: 97 % of reached stars inside'), ('bar', '20 parsecs')):
    m = 5 * f
    if kind == 'c': d.ellipse([x, y - m, x + 2 * m, y + m], fill=BLUE)
    if kind == 'b': d.polygon([(x + m, y - 1.2 * m), (x + 2.2 * m, y), (x + m, y + 1.2 * m), (x - .2 * m, y)], fill=ORANGE)
    if kind == 's': d.rectangle([x, y - m, x + 2 * m, y + m], fill=AQUA)
    if kind == 'n': d.ellipse([x + .5 * m, y - .5 * m, x + 1.5 * m, y + .5 * m], fill=(168, 166, 160))
    if kind == 'h': d.ellipse([x + .4 * m, y - .6 * m, x + 1.6 * m, y + .6 * m], outline=(168, 166, 160), width=int(f))
    if kind == 'o': d.ellipse([x - m * .5, y - m * 1.5, x + 2.5 * m, y + 1.5 * m], outline=INK, width=int(1.4 * f))
    if kind in 'lf' : d.line([x, y, x + 3 * m, y], fill=(112, 96, 80) if kind == 'l' else (120, 120, 116), width=int(1.6 * f)); x += m
    if kind == 'bar': d.line([x, y, x + 20 * k, y], fill=INK, width=int(2 * f)); x += 20 * k - 2 * m
    d.text((x + 3.4 * m, y - 9 * f), name, fill=INK, font=font(13.5 * f)); x += 3.4 * m + d.textlength(name, font=font(13.5 * f)) + 24 * f
im.resize((w, im.height // S), Image.LANCZOS).save(OUT + '/region.png')
