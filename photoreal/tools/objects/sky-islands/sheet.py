"""Puts words and rows on picture sheets. python3 sheet.py IN.pgm OUT.png cols label,label,..."""
import sys
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
im = Image.open(sys.argv[1]).convert('RGB'); cols = int(sys.argv[3]); w = im.width // cols; d = ImageDraw.Draw(im)
for i, t in enumerate(sys.argv[4].split(',')): d.text((i % cols * w + 8, i // cols * w + 6), t, fill=(90, 90, 90), font=F(max(12, w // 22)))
im.save(sys.argv[2])
