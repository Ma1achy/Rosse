"""One sheet of drawings, a name on each. python3 montage.py SHEET names... (reads out/NAME.pgm, writes out/SHEET.png)"""
import sys
from PIL import Image, ImageDraw, ImageFont
n = sys.argv[2:]; I = [Image.open(f'out/{q}.pgm').convert('L') for q in n]; w = 960; I = [i.resize((w, w * i.height // i.width), Image.LANCZOS) for i in I]; h = max(i.height for i in I) + 6
c = 2; S = Image.new('L', (c * (w + 6), -(-len(I) // c) * h), 200); d = ImageDraw.Draw(S)
for k, i in enumerate(I): S.paste(i, (k % c * (w + 6), k // c * h)); d.text((k % c * (w + 6) + 8, k // c * h + 4), n[k], font=ImageFont.load_default(26), fill=0)
S.save(f'out/{sys.argv[1]}.png')
