"""python3 black-sheet.py DIR OUT.png [columns]: black shapes of `porter shapes` on one sheet, with their notes (DIR/shapes.txt: a|b|c|d)."""
import sys; from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 4; L = [l.strip().split('|') for l in open(f'{d}/shapes.txt')]; w, h = Image.open(f'{d}/00.pgm').size; r = -(-len(L) // n); im = Image.new('L', (n * w, r * (h + 60)), 255); p = ImageDraw.Draw(im); f = ImageFont.truetype('DejaVuSans.ttf', 26) if True else None
for i, l in enumerate(L): x, y = i % n * w, i // n * (h + 60); im.paste(Image.open(f'{d}/{i:02}.pgm'), (x, y)); p.text((x + 20, y + h + 6), '   '.join(l), fill=90, font=f)
im.save(out)
