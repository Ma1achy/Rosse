"""sheet.py OUT COLUMNS name[=label] ...: pictures out/name.png side by side, with their labels written on them."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
o, c, *n = sys.argv[1:]; c = int(c); q = [x.split('=', 1) + [''] for x in n]; im = [Image.open(x[0] if os.path.exists(x[0]) else f'out/{x[0]}.png').convert('RGB') for x in q]
w, h = max(i.width for i in im), max(i.height for i in im); r = -(-len(im) // c); m = Image.new('RGB', (c * w + 8 * (c - 1), r * h + 8 * (r - 1))); d = ImageDraw.Draw(m); f = ImageFont.load_default(size=max(18, w // 28))
for k, (i, x) in enumerate(zip(im, q)):
    a, b = k % c * (w + 8), k // c * (h + 8); m.paste(i, (a, b))
    if x[1]: d.text((a + w // 50, b + w // 60), x[1], fill=(255, 255, 255), font=f, stroke_width=max(2, w // 500), stroke_fill=(0, 0, 0))
os.makedirs(os.path.dirname(o) or '.', exist_ok=True); m.save(o)
