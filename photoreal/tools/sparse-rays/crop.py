"""crop.py <out.png> <x,y,w,h> <zoom> <name> ... : native crops side by side, nearest zoom, labelled; `a|b` = |a-b| x 8; `~a` = fine detail x 30."""
import sys, numpy as np
from PIL import Image, ImageDraw
R = '$LAB/tmp/bakeoff/sparse-rays/raw/'
out, box, zoom, names = sys.argv[1], [int(v) for v in sys.argv[2].split(',')], int(sys.argv[3]), sys.argv[4:]
load = lambda n: np.fromfile(R + n + '.rgba', np.uint8).reshape(1890, 3024, 4)[box[1]:box[1] + box[3], box[0]:box[0] + box[2], :3]
cols = min(len(names), max(1, 1560 // (box[2] * zoom))); rows = -(-len(names) // cols)
im = Image.new('RGB', (cols * (box[2] * zoom + 6), rows * (box[3] * zoom + 18)), 'white'); dr = ImageDraw.Draw(im)
for i, n in enumerate(names):
    if '|' in n: x = np.clip(np.abs(load(n.split('|')[0]).astype(int) - load(n.split('|')[1])) * 8, 0, 255).astype(np.uint8)
    elif n[0] == '~': y = Image.fromarray(load(n[1:])).convert('L'); y = np.asarray(y, np.float32); b = np.asarray(Image.fromarray(y).resize((max(1, y.shape[1] // 9), max(1, y.shape[0] // 9)), 4).resize((y.shape[1], y.shape[0]), 2)); x = np.repeat(np.clip(128 + 30 * (y - b), 0, 255).astype(np.uint8)[..., None], 3, 2)
    else: x = load(n)
    X, Y = i % cols * (box[2] * zoom + 6), i // cols * (box[3] * zoom + 18)
    dr.text((X + 2, Y + 2), n, fill='black'); im.paste(Image.fromarray(x).resize((box[2] * zoom, box[3] * zoom), 0), (X, Y + 16))
im.save('$LAB/tmp/bakeoff/sparse-rays/images/' + out)
