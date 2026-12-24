"""label.py SHEET.png COLS [title]: writes the seed and name from SHEET.tsv on each cell."""
import sys
from PIL import Image, ImageDraw, ImageFont
p, cols = sys.argv[1], int(sys.argv[2]); im = Image.open(p).convert('RGB'); text = open(p.replace('.png', '.tsv')).read().splitlines(); green = '\ttall\t' in text[0]; rows = [l.split('\t') for l in text[1:]]
n = len(rows); w = im.width // cols; h = im.height // -(-n // cols); d = ImageDraw.Draw(im); f = ImageFont.load_default(max(12, h // 20))
for i, r in enumerate(rows):
    x, y = i % cols * w, i // cols * h; bad = not green and len(r) > 14 and r[14] != '-'
    d.text((x + 6, y + h - h // 11), f"{r[0]} {r[1].rsplit('-', 1)[0]}" + (f" {float(r[2]):.3g} {'m' if green else 'kg'}" if len(r) > 2 else '') + ('  FAULT' if bad else ''), fill=(170, 40, 20) if bad else (40, 40, 40), font=f)
im.save(p)
