"""Joins pictures: sheet.py out.png columns width a.png[=label] b.png ...   Labels are written on the picture itself."""
import sys
from PIL import Image, ImageDraw, ImageFont
def font(s):
    try: return ImageFont.load_default(size=s)
    except TypeError: return ImageFont.load_default()
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); it = [(a.split('=', 1) + [''])[:2] for a in sys.argv[4:]]; im = []
for p, l in it:
    i = Image.open(p).convert('RGB'); i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS)
    if l: d = ImageDraw.Draw(i); f = font(max(16, w // 34)); b = d.textbbox((0, 0), l, font=f); d.rectangle((0, 0, b[2] + 20, b[3] + 14), fill=(0, 0, 0)); d.text((10, 5), l, font=f, fill=(255, 255, 255))
    im.append(i)
rows = [im[k:k + cols] for k in range(0, len(im), cols)]; H = [max(i.height for i in r) for r in rows]; o = Image.new('RGB', (cols * w, sum(H)), (24, 24, 24)); y = 0
for r, h in zip(rows, H):
    for x, i in enumerate(r): o.paste(i, (x * w, y))
    y += h
o.save(out)
