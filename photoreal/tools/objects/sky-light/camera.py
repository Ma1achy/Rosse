"""Bands to picture, with planet-air's camera: white is a white card facing the star just outside the air, `expo` times over; lens glare from true brightness.
python3 camera.py IN.lin OUT.png [expo=1] [glare=1] [fov=50] [stars=0] [sat=1.12] [toe=1.3] [star=earth]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'planet-air')); sys.path.insert(0, os.path.join(HERE, '..', 'planet-air', 'edge'))
import numpy as np, develop as D, film as F
XYZ = np.array([[9.39, 2.05, 30.38, 30.97], [-2.98, 14.29, 47.0, 13.86], [33.8, 38.3, 1.01, .04]])
RGB = np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]]) @ XYZ
def light(name='earth'):
    """The star's own light, four bands, from the .air file."""
    f = np.fromfile(f'{HERE}/out/{name}.air', '<f4'); return f[6 + 4 + 16:6 + 4 + 16 + 4].astype(float)
def load(p): I = D.load(p); return I[..., :4], I[..., 4:]
def rgb(L): return L @ RGB.T
def picture(L, star='earth', expo=1., fov=50., glare=1., toe=1.3, sat=1.12, stars=0., trans=None, seed=4):
    E = rgb(light(star)); X = rgb(L); px = np.degrees(2 * np.tan(np.radians(fov) / 2) / L.shape[1])
    if stars: X = X + D.stars(np.concatenate([X, np.repeat(trans[..., 1:2], 3, -1)], -1), px, seed=seed, gain=stars)
    G = D.spread(X, px, .04 * glare) if glare else X; card = E @ D.Y / np.pi
    return D.srgb(D.film(D.gamut(G @ F.white(E).T * expo / card), toe=toe, sat=sat))
def args(a): return {k: (float(v) if k != 'star' else v) for k, v in (x.split('=') for x in a)}
if __name__ == '__main__': L, T = load(sys.argv[1]); D.save(picture(L, trans=T, **args(sys.argv[3:])), sys.argv[2])
