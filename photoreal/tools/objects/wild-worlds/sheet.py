"""A sheet of pictures with plain captions. python3 sheet.py OUT.png WIDTH COLUMNS picture=caption ..."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, w, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); it = [a.split('=', 1) for a in sys.argv[4:]]; cw = w // n; im = []
for p, c in it: i = Image.open(p).convert('RGB'); im.append((i.resize((cw, round(i.height * cw / i.width)), Image.LANCZOS), c))
h = max(i.height for i, _ in im); f = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
try: ft = ImageFont.truetype(f, max(15, cw // 46))
except OSError: ft = ImageFont.load_default(max(15, cw // 46))
b = ft.size * 2; o = Image.new('RGB', (cw * n, (h + b) * -(-len(im) // n)), (16, 16, 18)); d = ImageDraw.Draw(o)
for k, (i, c) in enumerate(im): x, y = k % n * cw, k // n * (h + b); o.paste(i, (x, y)); d.text((x + 10, y + h + ft.size // 2), c, font=ft, fill=(225, 225, 222))
o.save(out)
