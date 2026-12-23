"""Print saved linear pictures again with the present film, without rendering: `python redevelop3.py DIR names`."""
from web import *
import scenes3 as S3_, star3 as T3
class _C: pass
def again(d, n):
    im = np.load('%s/%s.npz' % (d, n))['rgb'].astype(float); c = _C()
    if n in S3_.VIEWS3: _, cam_, _, stops, note = S3_.VIEWS3[n]; c.pix = cam_().pix; wb = DAY_; w = light(EYE, S3_.VIEWS3[n][2])[1]
    else: raise SystemExit('only the binaries: the others draw in seconds')
    D.save('%s/%s.png' % (d, n), show3(im * w, w, stops, wb, c), note)
DAY_ = S3_.DAY
if __name__ == '__main__': [again(sys.argv[1], n) for n in sys.argv[2:]]
