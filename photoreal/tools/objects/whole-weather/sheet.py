"""Sheet of pictures with their names: python3 sheet.py DIR OUT COLUMNS TILE_WIDTH [name ...]"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
d, out, nc, tw = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); names = sys.argv[5:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(d + '/*.png'))]
names = [n for n in names if os.path.exists(f'{d}/{n}.png')]; im = [Image.open(f'{d}/{n}.png').convert('RGB') for n in names]; th = int(tw * im[0].height / im[0].width); s = max(12, tw // 26); bar = int(s * 1.7)
def face(z):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, z)
    return ImageFont.load_default(z)
F = face(s); nr = -(-len(im) // nc); o = Image.new('RGB', (nc * tw + (nc - 1) * 6, nr * (th + bar)), (16, 17, 19)); D = ImageDraw.Draw(o)
for i, (n, m) in enumerate(zip(names, im)):
    x, y = i % nc * (tw + 6), i // nc * (th + bar); o.paste(m.resize((tw, th), Image.LANCZOS), (x, y)); t = n
    for f in (f'{d}/{n}.lin.txt',):
        if os.path.exists(f): t = open(f).read().split('|')[0]
    D.text((x + 6, y + th + bar * .14), t, fill=(214, 216, 220), font=F)
o.save(out, **({'quality': 90} if out.endswith('jpg') else {})); print(o.size)
