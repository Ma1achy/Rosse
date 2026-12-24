"""A sheet with numbers instead of names, in an order from a seed, for a judge who has not seen it: blind.py OUT.jpg SEED COLUMNS TILE pictures...   prints the key"""
import sys, random
from PIL import Image, ImageDraw, ImageFont
o, seed, nc, tw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); f = sys.argv[5:]; random.Random(seed).shuffle(f)
im = [Image.open(x).convert('RGB') for x in f]; th = tw * im[0].height // im[0].width; O = Image.new('RGB', (nc * tw, -(-len(f) // nc) * th)); D = ImageDraw.Draw(O); F = ImageFont.load_default(28)
for i, m in enumerate(im): x, y = i % nc * tw, i // nc * th; O.paste(m.resize((tw, th), Image.LANCZOS), (x, y)); D.text((x + 10, y + 6), str(i + 1), fill=(255, 60, 40), font=F)
O.save(o, quality=92); print('  '.join(f'{i + 1}={x}' for i, x in enumerate(f)))
