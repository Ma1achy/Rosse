"""Says on the picture what it is: python3 stamp.py in.png out.png "words" """
import sys
from PIL import Image, ImageDraw, ImageFont
i = Image.open(sys.argv[1]).convert('RGB'); s = max(13, i.width // 96); f = ImageFont.load_default(s); t = 'offline drawing' + (': ' + sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else ''); d = ImageDraw.Draw(i, 'RGBA'); b = d.textbbox((0, 0), t, font=f); y = i.height - b[3] - s
d.rectangle([0, y - s // 3, b[2] + 2 * s, i.height], fill=(0, 0, 0, 120)); d.text((s, y), t, font=f, fill=(255, 255, 255, 235)); i.save(sys.argv[2])
