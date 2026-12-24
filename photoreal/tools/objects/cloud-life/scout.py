"""Small quick views of one sky from many heights and bearings, to choose where to stand. python3 scout.py SKYSCENE OUT z1,z2,.. yaw1,yaw2,.."""
import sys, numpy as np
import sky as K, draw as D, views as S
from PIL import Image
def scout(c, zs, yaws, W=320, pitch=None, fov=62):
    s = K.Sky(c['sky'], c['causes'], c['sun'], blocks=K.SMALL, verbose=False); [s.flash(*f[:3], joules=f[4], seed=f[3]) for f in c.get('flashes', [])]; h = W * 9 // 16; im = Image.new('RGB', (W * len(yaws), h * len(zs))); x, y = c['cam'][:2]
    for j, z in enumerate(zs):
        for i, a in enumerate(yaws): X = s.light(s.look(W, h, (x, y, z, a, c['cam'][4] if pitch is None else pitch, fov), None, spp=1, q=1.4, flash=c.get('amp', ()))); im.paste(D.words(D.u8(K.develop(X, level=c.get('level', .2), contrast=1.7, sat=1.12)), [f'z {z} yaw {a}'], size=12), (i * W, j * h))
    return im
if __name__ == '__main__': v = lambda t: [float(q) for q in t.split(',')]; scout(S.SCENES[sys.argv[1]], v(sys.argv[3]), v(sys.argv[4])).save(sys.argv[2])
