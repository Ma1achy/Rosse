"""python3 isle-sheet.py DIR OUT.png: the 24 black shapes of `isle shapes` on one sheet, the kept six framed."""
import sys
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1:3]; L = [l.split('|') for l in open(d + '/shapes.txt').read().split('\n') if l]; W, H = 640, 470; o = Image.new('RGB', (6 * W, 4 * H), 'white'); g = ImageDraw.Draw(o); f = ImageFont.load_default(size=24); s = ImageFont.load_default(size=19)
for i, l in enumerate(L):
    x, y = i % 6 * W, i // 6 * H; o.paste(Image.open(f'{d}/shape-{i:02}.pgm').convert('RGB').resize((640, 419), Image.LANCZOS), (x, y)); g.text((x + 14, y + 8), f'{i + 1}  {l[0]}', font=f, fill='black'); g.text((x + 14, y + 424), f'{int(l[1]):,} t   sits {float(l[2]):+.1f} m   leans {l[3]} deg   GM {l[4]} m   quills {l[5]}' + ('' if int(l[6]) < 3 else '   DOES NOT FLOAT'), font=s, fill=(170, 30, 20) if int(l[6]) >= 3 or float(l[4]) < .5 else (60, 60, 60))
    if i < 6: g.rectangle((x + 3, y + 3, x + W - 4, y + H - 4), outline=(200, 120, 0), width=5)
o.save(out)
