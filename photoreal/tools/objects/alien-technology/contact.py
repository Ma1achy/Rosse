"""Pictures side by side, with words: python3 contact.py out.png COLUMNS WIDTH file=words ..."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
C, W = int(sys.argv[2]), int(sys.argv[3]); L = [a.split('=', 1) for a in sys.argv[4:]]; L = [q for q in L if os.path.exists(q[0]) or print('missing', q[0])]; I = [Image.open(n).convert('RGB') for n, _ in L]
H = max(round(W * i.height / i.width) for i in I) + 30; o = Image.new('RGB', (C * W, -(-len(I) // C) * H), 'white'); d = ImageDraw.Draw(o)
for k, (i, (n, t)) in enumerate(zip(I, L)):
    x, y = k % C * W, k // C * H; o.paste(i.resize((W, round(W * i.height / i.width)), Image.LANCZOS), (x, y + 30)); d.text((x + 8, y + 4), t, font=ImageFont.load_default(20), fill=(20, 20, 20))
o.save(sys.argv[1])
