"""A strip under a picture that says what it is. python3 label.py in.png out.png "text"   ;   python3 label.py old.png new.png out.png "text"  (OLD left, NEW right)"""
import sys, glob
from PIL import Image, ImageDraw, ImageFont
f = next(iter(glob.glob('/usr/share/fonts/**/DejaVuSans.ttf', recursive=True)), None); F = lambda s: ImageFont.truetype(f, s) if f else ImageFont.load_default(s)
def strip(im, text): w, h = im.size; s = max(14, w // 80); o = Image.new('RGB', (w, h + 2 * s), (18, 18, 20)); o.paste(im, (0, 0)); ImageDraw.Draw(o).text((s // 2, h + s // 3), text, font=F(s), fill=(205, 205, 205)); return o
if len(sys.argv) == 4: strip(Image.open(sys.argv[1]).convert('RGB'), sys.argv[3]).save(sys.argv[2])
else:
    a, b = (Image.open(p).convert('RGB') for p in sys.argv[1:3]); w, h = 960, 540; o = Image.new('RGB', (2 * w + 8, h), (18, 18, 20)); d = ImageDraw.Draw(o)
    for i, (im, t) in enumerate(((a, 'OLD'), (b, 'NEW'))): o.paste(im.resize((w, h), Image.LANCZOS), (i * (w + 8), 0)); d.rectangle((i * (w + 8) + 10, 10, i * (w + 8) + 92, 42), fill=(18, 18, 20)); d.text((i * (w + 8) + 18, 13), t, font=F(24), fill=(240, 240, 240))
    strip(o, sys.argv[4]).save(sys.argv[3])
