"""Black shapes with number, name and world. sheet.py BLACK.bin OUT.png [KEPT numbers]"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__)); import ideas
b = open(sys.argv[1], 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); a = 255 - np.frombuffer(b[8:], 'u1').reshape(h, w); keep = {int(x) for x in sys.argv[3].split(',')} if len(sys.argv) > 3 else set()
i = Image.fromarray(a).convert('RGB'); d = ImageDraw.Draw(i); f = ImageFont.load_default(17); cw, ch = 480, 300
for k, n in enumerate(sorted(ideas.B)):
    x, y = k % 5 * cw, k // 5 * ch; nm, wd, *_ = ideas.NOTE[n]; d.text((x + 12, y + 8), f'{n}  {nm}, {wd.title()}', fill=(200, 60, 20) if n in keep else (110, 110, 110), font=f)
    if n in keep: d.rectangle((x + 3, y + 3, x + cw - 4, y + ch - 4), outline=(200, 60, 20), width=3)
i.save(sys.argv[2])
