"""label.py IN.png OUT.png "title" "what is known / likely / invented" [WIDTH]: writes the words and 'offline drawing' under a finished picture, at least 1600 wide."""
import sys
from PIL import Image, ImageDraw, ImageFont
i, o, a, b = sys.argv[1:5]; W = int(sys.argv[5]) if len(sys.argv) > 5 else 1600; im = Image.open(i).convert('RGB'); im = im if im.width >= W else im.resize((W, round(im.height * W / im.width)), Image.LANCZOS); W = im.width; k = W / 1600
f = lambda s, n='': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{n}.ttf', round(s * k)); d = ImageDraw.Draw(im); lines = []; w = ''
for t in b.split():
    if d.textlength(w + ' ' + t, font=f(19)) > W - 60 * k: lines.append(w); w = t
    else: w = (w + ' ' + t).strip()
lines.append(w); H = round((58 + 27 * len(lines)) * k); c = Image.new('RGB', (W, im.height + H), (18, 18, 20)); c.paste(im, (0, 0)); d = ImageDraw.Draw(c); y = im.height + 10 * k
d.text((30 * k, y), a, font=f(24, '-Bold'), fill=(235, 232, 225)); s = 'offline drawing'; d.text((W - 30 * k - d.textlength(s, font=f(19)), y + 3 * k), s, font=f(19), fill=(190, 186, 178)); y += 36 * k
for l in lines: d.text((30 * k, y), l, font=f(19), fill=(200, 197, 190)); y += 27 * k
c.save(o)
