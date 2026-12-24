#!/bin/sh
# Thirty black shapes, each with its name and what became of it, on one sheet.
cd "$(dirname "$0")"; mkdir -p out/sil; python3 - <<'P' > out/sil/todo
import csv
for r in csv.DictReader(open('records/imagined/ideas.tsv'), delimiter='\t'): print(r['name'])
P
xargs -P4 -I{} sh -c './target/release/small-animals look imagined/{} out/sil/{}.raw from=low black=1 w=480 h=360 spp=8 wide=1.75 hair=.2 2>/dev/null' < out/sil/todo
python3 - "$1" <<'P'
import csv, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
R = list(csv.DictReader(open('records/imagined/ideas.tsv'), delimiter='\t')); f = ImageFont.load_default(size=17); W, H = 400, 330; o = Image.new('RGB', (W * 6, H * 5), 'white'); d = ImageDraw.Draw(o); order = ['large and calm', 'swarm that acts as one', 'builder', "water's edge", 'glows for a reason']
for k, r in enumerate(sorted(R, key=lambda r: (order.index(r['role']), r['kept'] != 'kept'))):
    b = open(f"out/sil/{r['name']}.raw", 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); a = np.frombuffer(b[44:], '<f4').reshape(h, w, 4)[..., 0]; m = 1 - np.clip(a / 6, 0, 1); ys, xs = np.where(m > .5); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; i = Image.fromarray((255 * (1 - m[y0:y1, x0:x1])).astype('uint8')); s = min((W - 50) / i.width, (H - 95) / i.height); i = i.resize((max(1, int(i.width * s)), max(1, int(i.height * s))), Image.LANCZOS); x, y = k % 6 * W, k // 6 * H; o.paste(i, (x + (W - i.width) // 2, y + 20 + (H - 95 - i.height) // 2)); kept = r['kept'] == 'kept'
    d.text((x + 14, y + H - 64), f"{r['name']} ({r['world']})" + ('   KEPT' if kept else ''), font=f, fill=(0, 110, 60) if kept else (90, 90, 90)); d.text((x + 14, y + H - 42), r['role'], font=ImageFont.load_default(size=14), fill=(120, 120, 120)); d.rectangle((x + 3, y + 3, x + W - 4, y + H - 4), outline=(0, 130, 70) if kept else (215, 215, 215), width=3 if kept else 1)
o.save(sys.argv[1])
P
