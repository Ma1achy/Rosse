"""python3 sheet.py OUT.jpg WIDTH ACROSS A.png B.png ...   pictures side by side, for looking"""
import sys
from PIL import Image
o, w, n, f = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]; a = [Image.open(x).convert('RGB') for x in f]; a = [i.resize((w, w * i.height // i.width), Image.LANCZOS) for i in a]; h = max(i.height for i in a)
s = Image.new('RGB', (n * w, ((len(a) - 1) // n + 1) * h)); [s.paste(i, (k % n * w, k // n * h)) for k, i in enumerate(a)]; s.save(o, quality=92)
