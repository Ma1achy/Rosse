"""sheet.py OUT COLUMNS WIDTH picture[:words] ... : pictures side by side, words written on them."""
import sys
from PIL import Image, ImageDraw, ImageFont
def label(im, t):
    if not t: return im
    d = ImageDraw.Draw(im); s = max(16, im.width // 32); f = ImageFont.load_default(s); b = d.textbbox((0, 0), t, font=f); d.rectangle((0, 0, b[2] + s, b[3] + s * .8), fill=(0, 0, 0)); d.text((s / 2, s * .3), t, fill=(255, 255, 255), font=f); return im
out, n, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ims = []
for a in sys.argv[4:]: p, _, t = a.partition(':'); i = Image.open(p).convert('RGB'); ims.append(label(i.resize((w, round(i.height * w / i.width)), Image.LANCZOS), t))
rows = [ims[i:i + n] for i in range(0, len(ims), n)]; H = [max(i.height for i in r) for r in rows]; o = Image.new('RGB', (w * n, sum(H)))
for k, r in enumerate(rows):
    for j, i in enumerate(r): o.paste(i, (j * w, sum(H[:k])))
o.save(out)
