"""Plans of settlements: python3 plan.py plan.json out.png [columns]. One colour for each kind of building, darker is older; grey is the height of the ground."""
import json, math, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
L = json.load(open(sys.argv[1])); C = int(sys.argv[2 + 1]) if len(sys.argv) > 3 else 3; S = 900; H = S + 150; F = ImageFont.load_default; R = math.radians
im = Image.new('RGB', (C * S, -(-len(L) // C) * H), (250, 248, 243)); HUE = [(196, 92, 48), (44, 110, 140), (110, 140, 60), (120, 70, 130), (200, 160, 50)]
FROM = dict(worn='noon sun', slab='', street='the sun, always', cord='wind, always', none='', stream='current, always')
for k, q in enumerate(L):
    r = q['reach']; N = q['N']; z = np.array(q['z']).reshape(N, N); gy, gx = np.gradient(z); sh = np.clip(.90 + (gx - gy) * .16 / max(.02, np.abs(gx).max()), .7, 1.0); a = (np.stack([sh * 238, sh * 234, sh * 222], -1)[::-1]).astype(np.uint8)
    t = Image.fromarray(a).resize((S * 2, S * 2), Image.BICUBIC); d = ImageDraw.Draw(t); P = lambda x, y: ((x / r * .97 + 1) * S, (1 - y / r * .97) * S)
    if z.max() > z.min():
        for lv in np.linspace(z.min(), z.max(), 12)[1:-1]:  # height lines
            m = Image.fromarray(((z[::-1] > lv) * 255).astype(np.uint8)).resize((S * 2, S * 2), Image.BICUBIC); e = np.array(m); b = (e > 127); ed = b ^ np.roll(b, 2, 0) | b ^ np.roll(b, 2, 1); ed[:4] = 0; ed[:, :4] = 0; arr = np.array(t); arr[ed] = (arr[ed] * .86).astype(np.uint8); t = Image.fromarray(arr)
        d = ImageDraw.Draw(t)
    for w in sorted(q['ways'], key=lambda w: w['busy']): d.line([P(*p) for p in w['pts']], fill=(150, 130, 100), width=int(3 + 13 * w['busy'] ** .6), joint='curve')
    kinds = []; [kinds.append(l['form']) for l in q['lots'] if l['form'] not in kinds]; y0 = min(l['year'] for l in q['lots']); y1 = max(l['year'] for l in q['lots']) + 1
    for l in sorted(q['lots'], key=lambda l: l['z']):
        c, s = math.cos(R(l['yaw'])), math.sin(R(l['yaw'])); u, v = l['len'] / 2, l['wide'] / 2; n = 30 if l['form'] in ('quiet', 'warm ring', 'chord', 'envelope', 'knot', 'bell') else 4
        pts = [(u * math.cos(b), v * math.sin(b)) for b in [2 * math.pi * i / n for i in range(n)]] if n > 4 else [(u, -v), (u, v), (-u, v), (-u, -v)]; f = .55 + .75 * (l['year'] - y0) / (y1 - y0); h = HUE[kinds.index(l['form']) % 5]
        d.polygon([P(l['x'] + a * c - b * s, l['y'] + a * s + b * c) for a, b in pts], fill=tuple(int(min(255, x * f)) for x in h), outline=(40, 35, 30))
    if q['kind'] == 'cord':  # they live above each other: the lower half shows the same town from the side
        d.rectangle([0, 1.02 * S, 2 * S, 2 * S], fill=(226, 222, 212)); d.line([(0, 1.02 * S), (2 * S, 1.02 * S)], fill=(90, 90, 90), width=3); d.text((30, 1.03 * S), 'from the side; walls of the gorge left out; ground at the foot', font=F(38), fill=(60, 60, 60)); g = 1.95 * S; e = .92 * S / 52; d.rectangle([0, g, 2 * S, 2 * S], fill=(170, 140, 105))
        for l in sorted(q['lots'], key=lambda l: l['y']): X = P(l['x'], 0)[0]; w = max(4, l['len'] / 2 / r * .97 * S); y = g - l['z'] * e; h = l['high'] * e; f = .55 + .75 * (l['year'] - y0) / (y1 - y0); d.line([(X, y - 26), (X, y)], fill=(60, 50, 40), width=2); (d.ellipse if l['form'] in ('bell', 'knot') else d.rectangle)([X - w, y, X + w, y + h], fill=tuple(int(min(255, v * f)) for v in HUE[kinds.index(l['form']) % 5]), outline=(40, 35, 30))
    t = t.resize((S, S), Image.LANCZOS); d = ImageDraw.Draw(t); L10 = 10 ** math.floor(math.log10(r * .7)); px = L10 / r * .97 * S / 2; d.line([(30, S - 30), (30 + px, S - 30)], fill=(30, 30, 30), width=4); d.text((30, S - 62), f"{L10:g} m", font=F(22), fill=(30, 30, 30))
    if FROM[q['kind']]: b = R(q['from']); X, Y = S / 2 + .40 * S * math.cos(b), S / 2 - .40 * S * math.sin(b); d.line([(X, Y), (X - 70 * math.cos(b), Y + 70 * math.sin(b))], fill=(200, 60, 20), width=6); d.ellipse([X - 9, Y - 9, X + 9, Y + 9], fill=(200, 60, 20)); d.text((min(X - 40, S - 170), Y + 12 if Y < S - 60 else Y - 90), FROM[q['kind']], font=F(22), fill=(170, 40, 10))
    x, y = k % C * S, k // C * H; im.paste(t, (x, y)); d = ImageDraw.Draw(im); d.text((x + 16, y + S + 8), f"{q['id'].upper()}, year {q['year']}: {len(q['lots'])} plots, about {q['bodies']:,} bodies", font=F(28), fill=(20, 20, 20)); d.text((x + 16, y + S + 48), q['base'][:88], font=F(20), fill=(70, 70, 70)); cx = x + 16
    for i, n in enumerate(kinds): d.rectangle([cx, y + S + 88, cx + 22, y + S + 110], fill=HUE[i % 5]); d.text((cx + 30, y + S + 86), n, font=F(20), fill=(40, 40, 40)); cx += 48 + 11 * len(n)
im.save(sys.argv[2])
