"""caption.py IN.png OUT.png 'words': writes what it is, and 'offline drawing', in a corner."""
import sys
from PIL import Image, ImageDraw, ImageFont
i = Image.open(sys.argv[1]).convert('RGB'); d = ImageDraw.Draw(i); f = ImageFont.load_default(size=max(16, i.width // 110)); t = sys.argv[3] + '  |  offline drawing'; x, y = i.width // 96, i.height - i.width // 60; b = d.textbbox((x, y), t, font=f); d.rectangle((b[0] - 8, b[1] - 6, b[2] + 8, b[3] + 6), fill=(12, 12, 14)); d.text((x, y), t, font=f, fill=(214, 212, 206)); i.save(sys.argv[2])
