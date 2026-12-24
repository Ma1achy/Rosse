"""Contact strip of clip frames: python3 strip.py OUT NAME[,NAME] columns"""
import sys, glob, os
from PIL import Image
L = [f for n in sys.argv[2].split(',') for f in sorted(glob.glob(f'out/clip-{n}/[0-9]*.png'))]; k = int(sys.argv[3]); every = max(1, len(L) // (int(sys.argv[4]) if len(sys.argv) > 4 else len(L))); L = L[::every]
o = Image.new('RGB', (k * 480, 300 * ((len(L) + k - 1) // k)))
for i, f in enumerate(L): o.paste(Image.open(f).resize((480, 300)), (i % k * 480, i // k * 300))
o.save(sys.argv[1])
