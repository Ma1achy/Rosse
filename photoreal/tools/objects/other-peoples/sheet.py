"""Pictures side by side with words: python3 sheet.py out.png COLUMNS WIDTH name=words ... (names are out/NAME.png)"""
import sys
from PIL import Image, ImageDraw, ImageFont
C, W = int(sys.argv[2]), int(sys.argv[3]); L = [a.split('=', 1) for a in sys.argv[4:]]; I = [Image.open(n if '/' in n else f'out/{n}.png').convert('RGB') for n, _ in L]; H = max(int(W * i.height / i.width) for i in I) + 40; o = Image.new('RGB', (C * W, -(-len(I) // C) * H), 'white'); d = ImageDraw.Draw(o)
for k, (i, (n, t)) in enumerate(zip(I, L)): x, y = k % C * W, k // C * H; o.paste(i.resize((W, int(W * i.height / i.width)), Image.LANCZOS), (x, y + 38)); d.text((x + 8, y + 6), t, font=ImageFont.load_default(24), fill=(20, 20, 20))
o.save(sys.argv[1])
