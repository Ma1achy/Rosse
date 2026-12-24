"""Pictures side by side with their names. python3 side.py OUT.png cols IN.lin... [-- film options]"""
import sys, numpy as np, camera as P, develop as D
from PIL import Image, ImageDraw
a = sys.argv[1:]; o = P.args(a[a.index('--') + 1:]) if '--' in a else {}; a = a[:a.index('--')] if '--' in a else a
im = [(p.split('/')[-1][:-4], P.picture(P.load(p)[0], trans=P.load(p)[1], **o)) for p in a[2:]]; c = int(a[1]); h, w = im[0][1].shape[:2]; r = -(-len(im) // c); S = Image.new('RGB', (c * w, r * h)); dr = ImageDraw.Draw(S)
for i, (n, x) in enumerate(im): X, Y = i % c * w, i // c * h; S.paste(Image.fromarray((np.clip(x, 0, 1) * 255).astype('u1')).resize((w, h)), (X, Y)); dr.text((X + 6, Y + 4), n, fill=(255, 255, 0))
S.save(a[0])
