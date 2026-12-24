"""One sheet of black shapes, each row to its own scale, a person or the moon rocket beside for size. outlines.py OUT.png"""
import sys, re, json, numpy as np; from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
D = 'out/flat/'; idx = json.load(open('records/index.json'))['records']; F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
def load(n): b = open(D + n + '.pgm', 'rb').read(200); k = float(re.search(rb'# (\S+)', b).group(1)); return Image.open(D + n + '.pgm').convert('L'), k
W = 3000; names = {1: 'FIRST ROCKETS', 2: 'STAGES THROWN AWAY', 3: 'WINGS', 4: 'BACK ON ITS FIRE', 5: 'NEAR FUTURE', 6: 'FAR FUTURE', 7: 'ONE RULE BROKEN'}; rows = []
def person_like(s): return '0-person' if s < 5 else '2-three-to-the-moon'
for s in range(1, 8):
    ours = [r for r in idx if r['step'] == s and r['people'] == 'harbour-city-now']; them = [r for r in idx if r['step'] == s and r['people'] != 'harbour-city-now']; it = [(person_like(s), 'a person' if s < 5 else 'the moon rocket, 98 m', '')] + [(f"{s}-{r['id']}", r['id'], r['people'] if r in them else '') for r in ours + them]
    im = [(load(a), b, c) for a, b, c in it]; Hm = 560; tall = max(i.height * k for (i, k), _, _ in im); wide = sum(i.width * k for (i, k), _, _ in im); room = W - 120 - 34 * len(im); sc = min(Hm / tall, room / wide)
    # a few long flat ones may not crush the rest: they are drawn smaller by a stated factor
    fac = [1.] * len(im); need = Hm / np.percentile([i.height * k for (i, k), _, _ in im[1:]], 75)
    if sc < need * .75:
        sc = need * .85
        for q, ((i, k), _, _) in enumerate(im):
            if i.width * k * sc > 430: fac[q] = i.width * k * sc / 430
            if i.height * k * sc / fac[q] > Hm: fac[q] = max(fac[q], i.height * k * sc / Hm)
        sc *= min(1, room / sum(i.width * k * sc / f for ((i, k), _, _), f in zip(im, fac)))
    R = Image.new('L', (W, Hm + 130), 255); d = ImageDraw.Draw(R); d.text((40, 6), f'{s}  {names[s]}', fill=0, font=F(26)); total = sum(max(i.width * k * sc / f, 0) for ((i, k), _, _), f in zip(im, fac)); gap = (W - 80 - total) / len(im); x = 40 + gap / 2; base = Hm + 50
    for ((i, k), n, who), f in zip(im, fac):
        w, h = max(2, round(i.width * k * sc / f)), max(3, round(i.height * k * sc / f)); j = i.resize((w, h), Image.BOX); R.paste(j, (round(x), base - h)); lab = n + (f'  (1/{f:.0f})' if f > 1.5 else f'  (x{1/f:.1f})' if f > 1.05 else ''); tw = d.textlength(lab, font=F(17)); cx = min(max(x + w / 2, tw / 2 + 4), W - tw / 2 - 4); stag = 0 if (rows == [] or True) and im.index(((i, k), n, who)) % 2 == 0 else 22; d.text((cx - tw / 2, base + 8 + stag), lab, fill=0, font=F(17))
        if who: tw = d.textlength(who, font=F(15)); d.text((cx - tw / 2, base + 50), who, fill=110, font=F(15))
        x += w + gap
    m = 10 ** np.floor(np.log10(200 / sc)); m = m * (5 if 5 * m * sc < 200 else 2 if 2 * m * sc < 200 else 1); d.line((W - 60 - m * sc, 26, W - 60, 26), fill=0, width=5); t = f'{m:g} m'; d.text((W - 70 - m * sc - d.textlength(t, font=F(20)), 14), t, fill=0, font=F(20)); rows.append(R)
S = Image.new('L', (W, sum(r.height for r in rows) + 50), 255); y = 0
for r in rows: S.paste(r, (0, y)); y += r.height
ImageDraw.Draw(S).text((40, y + 8), 'offline drawing. Each row has its own scale (bar at the right); a factor in brackets marks a craft drawn smaller than its row. Second line: whose it is, if not people.', fill=60, font=F(20)); S.save(sys.argv[1])
