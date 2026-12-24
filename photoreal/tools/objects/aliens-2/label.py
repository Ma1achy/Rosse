"""Puts names, kept or dropped, and the reason under each idea of the sheet of black shapes. python3 label.py sheet.pgm ideas.json out.png"""
import json, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB'); L = json.load(open(sys.argv[2])); d = ImageDraw.Draw(im)
f = lambda s: ImageFont.load_default(s)
CW, CH = 1080, 420
for i, q in enumerate(L):
    x, y = i % 3 * CW, i // 3 * CH; k = q['kept']; c = (0, 95, 70) if k else (120, 60, 50)
    d.rectangle([x + 4, y + 2, x + CW - 6, y + CH - 4], outline=c if k else (205, 205, 205), width=5 if k else 1)
    d.text((x + 16, y + 8), f"{'KEPT' if k else 'dropped'}   {q['name']}   ({q['world'].upper()}, {q['role']})", font=f(25), fill=c)
    for j, t in enumerate(textwrap.wrap(q['line'] + '.  ' + ('Kept: ' if k else 'Dropped: ') + q['why'] + '.', 118)[:2]): d.text((x + 16, y + CH - 58 + 24 * j), t, font=f(19), fill=(40, 40, 40))
im.save(sys.argv[3])
