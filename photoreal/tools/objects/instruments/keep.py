"""keep.py ROUND DIR: small copy of every shot of this round, for the record of rounds."""
import sys, os
from PIL import Image
for l in open('shots.txt'):
    n = l.split('|')[0]
    if l[0] != '#' and os.path.exists(f'out/{n}.png'): a = Image.open(f'out/{n}.png').convert('RGB'); a.resize((960, a.height * 960 // a.width), Image.LANCZOS).save(f'{sys.argv[2]}/{int(sys.argv[1]):02d}-{n}.jpg', quality=88)
