"""picture.py BASE...: compose, expose on the picture itself, develop to BASE.png. BASE:EXPOSURE fixes the exposure."""
import sys
from develop import *
from compose import compose
for a in sys.argv[1:]:
    b, _, e = a.partition(':'); x, d, _ = compose(b); x.astype('f4').tofile(b + '.lin.f32')
    e = float(e) if e else .55 / max(np.percentile(gaussian_filter(x, (3, 3, 0)) @ LUMA, 92), 1e-300)
    Image.fromarray(develop(x, e)).save(b + '.png'); print(b, 'exposure %.3g' % e, 'target %.0f pc' % d['target']['pc'])
