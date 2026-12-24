"""One bearing, five distances, one body and one rule for all: nothing is swapped on the way in. python3 zoom.py OUT W"""
import sys, json; import numpy as np; import views as V, sky as K, draw as D; from PIL import Image
def strip(name, dist, W, spp=(1, 4), look=None):
    c = V.SCENES[name]; s = K.Sky(c['sky'], c['causes'], c['sun'], blocks=K.SMALL, verbose=False); A = K.node('herd.ts', json.dumps(dict(t=0., herds=c['herds']))) + c['more'](c['cam']); h = D.Herd(s, A, c['cam']); T = []; e = None
    for d in dist: q = list(c['close']); q[0] = d; q[3], q[4] = look or (q[1], q[2]); X = s.light(s.look(W, W * 9 // 16, V.stand(s, h, c['cam'], q), h, spp=spp[0], more=spp[1])); T.append(D.words(D.u8(K.develop(X, level=.22, contrast=1.6, sat=1.12)), [f'{d:g} km' if d >= 1 else f'{d * 1e3:g} m'], size=15))
    im = Image.new('RGB', (W * 2, T[0].height * -(-len(T) // 2))); [im.paste(t, (i % 2 * W, i // 2 * t.height)) for i, t in enumerate(T)]; return im
if __name__ == '__main__': strip('tarn_skin', [float(x) for x in sys.argv[3].split(',')], int(sys.argv[2])).save(sys.argv[1])
