"""Words under each outline: python3 label.py sheet.pgm sheet.json out.png TITLE"""
import json, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB'); L = json.load(open(sys.argv[2])); f = ImageFont.load_default; W, H, C = 640, 650, min(5, len(L)); T = 90
o = Image.new('RGB', (im.width, im.height + T), 'white'); o.paste(im, (0, T)); d = ImageDraw.Draw(o); d.text((20, 18), sys.argv[4], font=f(40), fill=(20, 20, 20))
for i, q in enumerate(L):
    x, y = i % C * W, i // C * H + T; ch = q.get('changed'); d.rectangle([x + 5, y + 3, x + W - 5, y + H - 4], outline=(170, 110, 30) if ch else (190, 190, 190), width=3 if ch else 1)
    d.text((x + 16, y + 8), f"{q['name']}  ({q['people'].upper()})  {q['size'][0]:g} x {q['size'][1]:g} m", font=f(24), fill=(0, 80, 90))
    for j, t in enumerate(textwrap.wrap(q['line'] + (f". CHANGED: {ch}" if ch else ''), 62)[:3]): d.text((x + 16, y + H - 84 + 25 * j), t, font=f(20), fill=(130, 75, 10) if ch else (50, 50, 50))
o.save(sys.argv[3])
