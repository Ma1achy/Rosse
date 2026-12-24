"""The ringed giant in the sky of tethra, by day and at the noon eclipse: drawn whole by ../ringed-giants for an eye on the moon, written as a picture to hang in the sky.
python3 giant.py OUTDIR WIDTH [lit,dark]      Folder of the giants' tools: ROSSE_RINGS, or ../  (solve saturn in planet-giants first)
The moon keeps to the plane of the planet's path; the giant is tilted 17 degrees to it, so the rings stand open and the star can still go behind the globe."""
import os, sys
at = os.environ.get('ROSSE_RINGS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.join(at, 'ringed-giants'))
import numpy as np, views as VW, scene as S, ringmodel as RM, develop as DV
from globe import screen
DIST, FOV, LAT = 5.86, 48., 15.                    # planet radii, degrees across the picture, how far above the rings the moon stands now
SUN = dict(lit=S.sun_at(12, 40 + 78), dark=S.sun_at(-LAT + 1.5, 40 + 180 + 2.5))
if __name__ == '__main__':
    out, w = sys.argv[1], int(sys.argv[2]); os.makedirs(out, exist_ok=True); M, TB = VW.planet('saturn')
    for n in (sys.argv[3] if len(sys.argv) > 3 else 'lit,dark').split(','):
        v = S.View(eye=S.sun_at(LAT, 40) * DIST, look=(0, 0, 0), fov=FOV, sun=SUN[n], theta=.0047, w=w, h=w, ss=3, roll=np.radians(-14)); L, cov = S.render(v, M, TB, RM.saturn(), VW.FLAT['saturn'], VW.HS['saturn'], gain=VW.GAIN['saturn'], cast=0., relief=.8); X = np.maximum(screen(L), 0)
        o = np.empty((w, w, 4), '<f4'); o[..., :3] = X / np.pi; o[..., 3] = 1 - np.asarray(cov).reshape(w, w)                # light sent back over light received, per steradian; the tracer multiplies by its star
        with open(f'{out}/giant-{n}.disc', 'wb') as f: np.array([w, w], '<u4').tofile(f); o.tofile(f)
        DV.save(f'{out}/giant-{n}.png', DV.picture(L, cov, v, 1., 1.3 if n == 'lit' else 12.)[0]); print(n, X.max((0, 1)), 'light over full', float((o[..., 1] * (2 * np.tan(np.radians(FOV / 2)) / w)**2).sum()), flush=True)
