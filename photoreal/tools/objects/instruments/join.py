"""join.py OUT.png COLS W files...: lays pictures side by side with their names, for looking over."""
import sys
from PIL import Image, ImageDraw, ImageFont
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); a = [(f, Image.open(f).convert('RGB')) for f in sys.argv[4:]]; a = [(f, i.resize((w, i.height * w // i.width), Image.LANCZOS)) for f, i in a]; h = max(i.height for _, i in a) + 18; s = Image.new('RGB', (w * min(c, len(a)), h * -(-len(a) // c))); d = ImageDraw.Draw(s)
for n, (f, i) in enumerate(a): s.paste(i, (n % c * w, n // c * h + 18)); d.text((n % c * w + 4, n // c * h + 2), f.split('/')[-1][:-4], font=ImageFont.load_default(size=13), fill=(230, 230, 230))
s.save(o)
