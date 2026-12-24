"""caption.py OUT WIDTH COLS FILE[=words] ...: one picture or a sheet of them, each with its words, and 'offline drawing' on all: the engine did not draw these."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, wide, cols, files = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
font = lambda n: ImageFont.truetype('DejaVuSans.ttf', n)
def words(im, at, t, n, anchor='la'):
    ImageDraw.Draw(im).text(at, t, font=font(n), fill=(255, 255, 255), stroke_width=max(1, n // 9), stroke_fill=(0, 0, 0), anchor=anchor)
gap, cell, ims = 8 if cols > 1 else 0, (wide - 8 * (cols - 1)) // cols if cols > 1 else wide, []
for a in files:
    p, _, t = a.partition('='); im = Image.open(p).convert('RGB'); im = im.resize((cell, round(im.height * cell / im.width)), Image.LANCZOS); n = max(16, cell // 42)
    if t: words(im, (n // 2, n // 3), t, n)
    ims.append(im)
rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]; H = sum(max(i.height for i in r) for r in rows) + gap * (len(rows) - 1)
sheet = Image.new('RGB', (wide, H), (18, 18, 18)); y = 0
for r in rows:
    for k, im in enumerate(r): sheet.paste(im, (k * (cell + gap), y))
    y += max(i.height for i in r) + gap
words(sheet, (wide - 12, H - 10), 'offline drawing', max(18, wide // 90), 'rs')
sheet.save(out, **({'quality': 91} if out.endswith('.jpg') else {}))
