"""Contact sheet of a clip's frames: look.py DIR OUT.jpg [every=4]"""
import sys, glob
from PIL import Image
f = sorted(glob.glob(sys.argv[1] + '/*.png'))[::int(sys.argv[3]) if len(sys.argv) > 3 else 4]; o = Image.new('RGB', (1920, -(-len(f) // 4) * 270))
for i, x in enumerate(f): o.paste(Image.open(x).convert('RGB').resize((480, 270)), (i % 4 * 480, i // 4 * 270))
o.save(sys.argv[2])
