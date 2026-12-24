"""label.py OUT_DIR NAME...: writes the words on each picture of out/ and saves it."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
def words(im, text='offline drawing'):
    d = ImageDraw.Draw(im); f = ImageFont.load_default(size=max(14, im.width // 90)); w = d.textlength(text, font=f); x, y = im.width - w - im.width // 80, im.height - im.width // 45
    d.text((x + 1, y + 1), text, fill=(0, 0, 0), font=f); d.text((x, y), text, fill=(215, 215, 210), font=f); return im
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in sys.argv[2:]: words(Image.open(f'out/{n}.png').convert('RGB')).save(f'{sys.argv[1]}/{n}.png', optimize=True)
