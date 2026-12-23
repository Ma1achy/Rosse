"""picture.py BASE...: compose, expose on the picture itself, develop to BASE.png. BASE:EXPOSURE fixes the exposure."""
import sys
def meter(x):
    """What a careful photographer sets: the brightest twentieth at middle tones, nothing large burnt out."""
    b = gaussian_filter(glare(x), (3, 3, 0)) @ LUMA; p = max(np.percentile(b, 93), 1e-300)
    night = np.clip((np.log10(p) + 4) / -2, 0, 1)                       # starlit scenes are left dark, so that stars keep their ranks
    return min((.42 - .22 * night) / p, 1.2 / max(np.percentile(b, 99.3), 1e-300))
from develop import *
from compose import compose
for a in sys.argv[1:] if __name__ == '__main__' else []:
    b, _, e = a.partition(':'); x, d, _ = compose(b); x.astype('f4').tofile(b + '.lin.f32')
    e = float(e) if e else meter(x)
    Image.fromarray(develop(x, e)).save(b + '.png'); print(b, 'exposure %.3g' % e, 'target %.0f pc' % d['target']['pc'])
