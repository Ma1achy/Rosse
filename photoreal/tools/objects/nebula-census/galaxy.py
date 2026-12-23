"""Four views of a galaxy: python galaxy.py STEM SIZE PX_PC OUT.png NAME BAR_PC   (STEM-0.f32 face-on and STEM-45.f32 from render.cpp)
Left the lines, right visible light; one exposure for both tilts of each. Exposure is set on the disc and not on the peaks:
the median inside the bright half of the light goes to a mid grey, so the middle rolls off and is not clipped."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from picture import bar, colours, develop, frame
def exposure(a, kind):
    y = np.sort(a.mean(-1).ravel()); half = np.cumsum(y) / y.sum()
    # Lines: half their light is in a few bright pixels, so the level is taken from the area: the brightest tenth of the disc's gas.
    return .035 / np.percentile(y, 90) if kind == 'lines' else .22 / y[np.searchsorted(half, .5)]
if __name__ == '__main__':
    stem, n, px, out, name, pc = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5], float(sys.argv[6]); sheet = Image.new('RGB', (2 * n + 6, 2 * n + 6), (12, 12, 12))
    for i, kind in enumerate(('lines', 'visible')):
        e = None
        for j, t in enumerate((0, 45)):
            a = colours(frame(f'{stem}-{t}.f32', n, n), kind); e = e or exposure(a, kind)
            sheet.paste(bar(Image.fromarray(develop(a, e)), px, pc, f'{name}, {"face-on" if not t else "45 degrees"}, {"H-alpha rose, [O III] teal, [S II] gold" if kind == "lines" else "visible"}'), (i * (n + 6), j * (n + 6)))
    sheet.save(out); print(out)
