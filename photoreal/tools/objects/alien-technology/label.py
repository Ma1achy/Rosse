"""Words under each outline: python3 label.py sheet.pgm sheet.json out.png TITLE [quiz]   quiz: numbers only, no names"""
import json, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB'); L = json.load(open(sys.argv[2])); f = ImageFont.load_default; W, H, C = 640, 650, 6; T = 80; quiz = len(sys.argv) > 5
o = Image.new('RGB', (im.width, im.height + T), 'white'); o.paste(im, (0, T)); d = ImageDraw.Draw(o); d.text((20, 18), sys.argv[4], font=f(38), fill=(20, 20, 20))
for i, q in enumerate(L):
    x, y = i % C * W, i // C * H + T; d.rectangle([x + 5, y + 3, x + W - 5, y + H - 4], outline=(190, 190, 190)); kg = q['kg']; w = f"{kg:.0f} kg" if kg < 2000 else f"{kg / 1000:.0f} t"
    d.text((x + 16, y + 8), str(i + 1) if quiz else f"{q['name']}  ({q['people']})  {q['size'][0]:g} x {q['size'][1]:g} m, {w}", font=f(22), fill=(0, 80, 90))
    if not quiz:
        for j, t in enumerate(textwrap.wrap(q['line'], 62)[:3]): d.text((x + 16, y + H - 82 + 25 * j), t, font=f(20), fill=(50, 50, 50))
o.save(sys.argv[3])
