"""tag.py PICTURE.png [size]: writes the names of PICTURE.tsv (x, y, text) on the picture."""
import sys
from PIL import Image, ImageDraw, ImageFont
p = sys.argv[1]; im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im); f = ImageFont.load_default(int(sys.argv[2]) if len(sys.argv) > 2 else im.width // 100); last = {}
for l in open(p.replace('.png', '.tsv')).read().splitlines():
    x, y, t = l.split('\t'); x, y = float(x), float(y); w = d.textlength(t, font=f); r = last.setdefault(y, [-1e9, 0]); x0 = min(max(4, x - w / 2), im.width - w - 4)
    up = 1 - r[1] if x0 < r[0] + 8 else 0; d.text((x0, y - f.size * (1 + 1.15 * up)), t, fill=(35, 35, 35), font=f); r[0] = max(r[0], x0 + w) if not up else x0 + w; r[1] = up
im.save(p)
