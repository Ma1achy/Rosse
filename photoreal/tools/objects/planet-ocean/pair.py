"""python3 pair.py OLD.png NEW.png OUT.png "what changed": the two side by side, OLD left and NEW right, written on the picture. Each half keeps 1920 px of width."""
import sys
from PIL import Image, ImageDraw, ImageFont
a, b, out, say = sys.argv[1:5]; f = lambda s: ImageFont.load_default(size=s); A, B = [Image.open(p).convert('RGB') for p in (a, b)]; w = 1920; A, B = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in (A, B)]; h = max(A.height, B.height); o = Image.new('RGB', (2 * w + 8, h + 64), 'white'); o.paste(A, (0, 64)); o.paste(B, (w + 8, 64)); d = ImageDraw.Draw(o)
for x, t in ((0, 'OLD'), (w + 8, 'NEW')): d.rectangle((x + 20, 84, x + 190, 158), fill='black'); d.text((x + 34, 90), t, font=f(56), fill='white')
d.text((20, 12), say, font=f(36), fill='black'); o.save(out)
