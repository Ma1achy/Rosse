"""python3 test_light.py: where the drop tables put the bows and the glory. Known: rainbow 40.5-42.4 degrees from the point opposite the Sun, violet inside;
glory's first ring shrinks as drops grow and is larger in red."""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'planet-atmospheres'))
import optics
from export_air import drops
def table():
    out = []; drops('earth', lambda *a: out.extend(np.asarray(x) for x in a), lambda P: P / (-np.trapezoid(P, optics.MU) / 2)); return out
def peak(P, lo, hi): t = 180 - np.degrees(optics.THETA); m = (t >= lo) & (t <= hi); return t[m][np.argmax(P[m])]
if __name__ == '__main__':
    cloud, rain = table(); b, r = 1, 8; L = optics.LAM
    vb, vr = peak(rain[b], 36, 48), peak(rain[r], 36, 48); print(f'rainbow: {L[b]*1e3:.0f} nm at {vb:.1f}, {L[r]*1e3:.0f} nm at {vr:.1f} degrees'); assert 39 <= vb < vr <= 43
    cb = peak(cloud[4], 30, 46); print(f'cloud bow at {cb:.1f} degrees'); assert 34 < cb < 42
    gb, gr = peak(cloud[b], 1.0, 5), peak(cloud[r], 1.0, 5); print(f'glory ring: {gb:.2f} blue, {gr:.2f} red'); assert 1.05 < gb < gr < 5
    print('ok')
