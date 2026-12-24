"""tiles.py OUT.png COLS W in.png...: pictures side by side, each W wide; name=path puts words on it."""
import sys
from PIL import Image, ImageDraw
from label import font
c, w = int(sys.argv[2]), int(sys.argv[3]); I = []
for a in sys.argv[4:]:
    n, p = a.split('=', 1) if '=' in a else ('', a); im = Image.open(p).convert('RGB'); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    if n: ImageDraw.Draw(im).text((w * .015, w * .012), n, fill=(255, 255, 255), font=font(max(12, w // 34)), stroke_width=2, stroke_fill=(0, 0, 0))
    I.append(im)
h = max(i.height for i in I); g = 6; r = -(-len(I) // c); o = Image.new('RGB', (c * w + (c - 1) * g, r * h + (r - 1) * g), (18, 18, 18))
for k, im in enumerate(I): o.paste(im, ((k % c) * (w + g), (k // c) * (h + g)))
o.save(sys.argv[1])
