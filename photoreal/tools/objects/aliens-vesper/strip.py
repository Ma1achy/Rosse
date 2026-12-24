"""Pictures of a clip on one sheet: python3 strip.py OUT.png DIR [across=3]"""
import glob, sys
from PIL import Image
I = [Image.open(p).convert('RGB') for p in sorted(glob.glob(sys.argv[2] + '/f*.png'))]; c = int(sys.argv[3]) if len(sys.argv) > 3 else 3; w, h = I[0].size; S = Image.new('RGB', (c * w, -(-len(I) // c) * h))
for k, i in enumerate(I): S.paste(i, (k % c * w, k // c * h))
S.save(sys.argv[1])
