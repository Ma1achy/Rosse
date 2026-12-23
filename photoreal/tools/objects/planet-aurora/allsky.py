"""One storm through a fisheye: poleward up, east on the left, as someone lying on the snow sees it. usage: python allsky.py outdir"""
import sys, numpy as np, scenes as C, develop as V, render as R
if __name__ == '__main__':
    T = R.tables(); row = []
    for m, ex in ((-15, 150), (2, 60), (6, 45), (12, 45), (30, 70), (70, 130), (70.05, 130), (70.1, 130)):          # the last three are 3 s apart: patches blink in place
        P = C.world(2, m, near=.35, size=1000, tab=T, expose=.2, ages=(0, 15, 45), far=(-900, -500, 1200, 860, 1.5)); row.append(V.camera(C.allsky(P, (0, -70), 480, t=m*60), ex))
    V.save(f'{sys.argv[1]}/allsky.png', np.vstack([np.hstack(row[:4]), np.hstack(row[4:])]))
