"""One picture, metered like a camera: the middle of the frame's light at a mid grey, held back so that the brightest cloud keeps its shape.
python3 develop.py IN.lin OUT.png [bias=0] [expo=] [fov=60] [stars=0]    bias in stops; the note beside the picture gives field of view and bias"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'sky-light'))
import numpy as np, camera as C
def meter(L, star='earth'):
    Y = np.maximum(C.rgb(L) @ C.D.Y / (C.rgb(C.light(star)) @ C.D.Y / np.pi), 1e-12)
    mid = np.exp(np.log(Y).mean()); hot = np.percentile(Y, 97); return min(.42 / mid, 1.45 / hot)
# daylight film: white is a card in the sun 45 degrees high, seen through the air, not outside it (star's beam there .93 .86 .76 of its own, red to blue)
FILM = np.array([.93, 1., 1.13])
def calm(L):
    """Single grains of the sampler: a pixel brighter or darker than all but one of its eight neighbours is brought to them. Shapes two pixels wide stay. (planet-weather)"""
    y = L.sum(-1); h, w = y.shape; p = np.pad(y, 1, mode='edge'); n = np.sort(np.stack([p[1 + a:1 + a + h, 1 + b:1 + b + w] for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]), 0); return L * (np.clip(y, n[1], n[6]) / np.maximum(y, 1e-12))[..., None]
def picture(p, bias=0., expo=None, fov=60., star='earth', **k):
    L, T = C.load(p); L = calm(L)
    if star == 'titan': # so deep a yellow lies outside what four bands can be turned into by the eye's curves: a camera with three narrow filters instead (red, 561, 473 and 429 nm). Our red band, 627 nm, sits in a methane line and is dark; red here is guessed from the slope between 473 and 561 nm, weakened to the orange that landers saw (OURS: this colour proves nothing)
        E = C.light(star); q = np.maximum(L / E, 1e-12); q[..., 3] = q[..., 2] * (q[..., 2] / q[..., 1]) ** .28; want = np.stack([q[..., 3], .9 * q[..., 2] + .1 * q[..., 1], .5 * q[..., 1] + .5 * q[..., 0]], -1) * C.rgb(E); L = want @ np.linalg.pinv(C.RGB.T)
    e = expo or meter(L, star) * 2. ** bias; L = L @ (C.RGB.T @ np.diag(FILM) @ np.linalg.pinv(C.RGB.T)).astype(float) if FILM is not None else L; return C.picture(L, star=star, expo=e, fov=fov, trans=T, **k), e
if __name__ == '__main__':
    a, b = sys.argv[1:3]; k = {x.split('=')[0]: x.split('=')[1] for x in sys.argv[3:]}; star = k.pop('star', 'earth'); k = {x: float(v) for x, v in k.items()}
    n = open(a + '.txt').read().split('|') if os.path.exists(a + '.txt') else None
    if n: k.setdefault('bias', float(n[1])); k.setdefault('fov', float(n[7]))
    k.setdefault('toe', 1.45)
    I, e = picture(a, star=star, **k); C.D.save(I, b); print(f'{b}: exposure {e:.2f}')
