"""Sheets of relatives (kin.png) and of seeds 1 to 48, none removed (seeds.png). kinsheet.py DIR OUT_DIR"""
import sys, re, os; from PIL import Image, ImageDraw, ImageFont
D, O = sys.argv[1], sys.argv[2]; F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
def cell(n, w, h):
    c = Image.new('L', (w, h), 255); p = f'{D}/{n}.pgm'
    if not os.path.exists(p): return c, 0
    k = float(re.search(rb'# (\S+)', open(p, 'rb').read(200)).group(1)); i = Image.open(p).convert('L'); s = min((w - 24) / i.width, (h - 56) / i.height); j = i.resize((max(2, round(i.width * s)), max(2, round(i.height * s))), Image.BOX); c.paste(j, ((w - j.width) // 2, h - 40 - j.height)); return c, i.height * k
fam = ['three-to-the-moon x float-up', 'winged-carrier x kite-home', 'moon-lander x five-down', 'torch x seed-of-many', 'mars-spin x hung-reef']; w, h = 240, 330; S = Image.new('L', (w * 10, h * 5 + 60), 255); d = ImageDraw.Draw(S); d.text((12, 8), 'offline drawing. Left: the design. Next eight: relatives from seeds 1 to 8. Right: a cross with the second named. Each cell to its own scale; its height is written.', fill=60, font=F(20))
for f in range(5):
    for q in range(10):
        c, m = cell(f'fam-{f}-{q}', w, h); S.paste(c, (q * w, 50 + f * h)); d.text((q * w + 10, 50 + f * h + h - 32), ('design ' if q == 0 else f'seed {q} ' if q < 9 else 'cross ') + f'{m:.0f} m', fill=0, font=F(16))
    d.text((10, 50 + f * h + 2), fam[f], fill=120, font=F(15))
S.save(O + '/kin.png'); L = [l.strip().split('|') for l in open(D + '/seeds.txt')]; w, h = 240, 300; S = Image.new('L', (w * 12 // 1, h * 4 + 60), 255) if False else Image.new('L', (w * 12, h * 4 + 60), 255); d = ImageDraw.Draw(S); no = [l for l in L if l[2] != 'kept']; d.text((12, 8), f'offline drawing. Seeds 1 to 48 in order, none removed. The measured test turns away {len(no)} of 48 (named). Each cell to its own scale.', fill=60, font=F(20))
for i, (s, a, v) in enumerate(L):
    c, m = cell(f'seed-{s}', w, h); x, y = i % 12 * w, 50 + i // 12 * h; S.paste(c, (x, y)); d.text((x + 8, y + h - 36), f'{s}  {a}', fill=0, font=F(14)); d.text((x + 8, y + h - 18), f'{m:.4g} m' + ('' if v == 'kept' else '  OUT: ' + v), fill=0 if v == 'kept' else 130, font=F(13))
S.save(O + '/seeds.png'); print(no)
