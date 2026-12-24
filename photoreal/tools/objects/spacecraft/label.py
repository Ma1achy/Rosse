"""Writes what a picture is on the picture itself. label.py IN.png OUT.png "words" """
import sys; from PIL import Image, ImageDraw, ImageFont
a = Image.open(sys.argv[1]).convert('RGB'); d = ImageDraw.Draw(a); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', max(12, a.width // 110)); t = 'offline drawing' + (': ' + sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else ''); w = d.textlength(t, font=f); x, y = a.width - w - 16, a.height - f.size - 14
d.text((x + 1, y + 1), t, font=f, fill=(0, 0, 0)); d.text((x, y), t, font=f, fill=(205, 205, 205)); a.save(sys.argv[2])
