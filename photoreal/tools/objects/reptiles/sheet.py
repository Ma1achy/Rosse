"""Puts the plain views of one grey model on one sheet. sheet.py out/NAME.raw OUT.png [LABEL]"""
import sys, os, numpy as np
from PIL import Image, ImageDraw
def view(p, g=1.45): b = open(p, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); a = np.frombuffer(b[44:], '<f4').reshape(h, w, 4)[..., :3]; return Image.fromarray((np.clip(a * g, 0, 1) ** (1 / 2.2) * 255 + .5).astype('u1'))
f = sys.argv[1]; S = Image.new('RGB', (1600, 1660), 'white')
for n, x, y in [('side', 0, 0), ('top', 0, 420), ('half', 0, 1040)]: S.paste(view(f'{f}.{n}.raw'), (x, y))
T = Image.new('RGB', (1600, 1120), 'white')
for n, x, y in [('hside', 0, 0), ('htop', 800, 0), ('hfront', 0, 560), ('hhalf', 800, 560)]: T.paste(view(f'{f}.{n}.raw'), (x, y))
o = sys.argv[2]; S.crop((0, 0, 1600, 1660)).save(o); T.save(o.replace('.png', '-head.png'))
