"""Names and words on the FIRST | NOW sheet. python3 label.py sheet.pgm out.png [names...]"""
import json, os, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
T = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/lines.json')); im = Image.open(sys.argv[1]).convert('RGB'); d = ImageDraw.Draw(im); f = lambda s: ImageFont.load_default(s); CW, CH = 1010, 400
for q, n in enumerate(sys.argv[3:] or list(T)):
    for c in (0, 1):
        x, y = c * CW, q * CH; k = (0, 95, 70) if c else (120, 60, 50); d.rectangle([x + 4, y + 3, x + CW - 6, y + CH - 4], outline=k if c else (190, 190, 190), width=4 if c else 2)
        d.text((x + 16, y + 8), f"{'NOW' if c else 'FIRST'}   {n}", font=f(28), fill=k)
        for j, t in enumerate(textwrap.wrap(T[n][c], 112)[:2]): d.text((x + 16, y + CH - 52 + 22 * j), t, font=f(18), fill=(40, 40, 40))
im.save(sys.argv[2])
