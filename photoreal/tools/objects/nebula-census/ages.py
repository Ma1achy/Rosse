"""One spiral at three ages, face-on: python ages.py DIR SIZE PX_PC OUT.png 4,7,13   (DIR/age_<t>.f32 from render.cpp). One exposure for all ages, set on the middle one."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from galaxy import exposure
from picture import bar, colours, develop, frame
d, n, px, out, ts = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5].split(','); s = Image.new('RGB', (len(ts) * (n + 6) - 6, 2 * n + 6), (12, 12, 12))
for j, kind in enumerate(('lines', 'visible')):
    a = {t: colours(frame(f'{d}/age_{t}.f32', n, n), kind) for t in ts}; e = exposure(a[ts[len(ts) // 2]], kind)
    for i, t in enumerate(ts): s.paste(bar(Image.fromarray(develop(a[t], e)), px, 5000, f'{t} Gyr old, {kind}'), (i * (n + 6), j * (n + 6)))
s.save(out); print(out)
