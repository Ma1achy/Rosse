"""python3 sheet.py OUT.png COLUMNS a.png b.png ...: pictures on one sheet, each with its name"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
o, c, L = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; I = [Image.open(p).convert('RGB') for p in L]; w = max(i.width for i in I); w = min(w, 1920 // 1); I = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in I]; h = max(i.height for i in I); r = -(-len(I) // c); S = Image.new('RGB', (c * w, r * (h + 26)), 'white'); d = ImageDraw.Draw(S); f = ImageFont.load_default(size=18)
for k, (i, p) in enumerate(zip(I, L)): x, y = k % c * w, k // c * (h + 26); S.paste(i, (x, y + 26)); d.text((x + 6, y + 3), os.path.basename(p)[:-4], font=f, fill='black')
S.save(o)
