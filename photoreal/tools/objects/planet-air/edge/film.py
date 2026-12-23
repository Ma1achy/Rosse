"""Light to picture for `edge`: planet-air's camera (../develop.py) with one exposure rule. A white card facing the star just outside the air is `expo` times
white; no meter. Glare comes from the true brightness of everything in the picture, through the same spread for all scenes.
python3 film.py IN.lin OUT.png [expo=1.6] [fov=60] [stars=0] [wb=0: the star's own light] [spread=1] [glare=1] [meter=0] [toe=1.12] [sat=1.08]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, develop as D
def white(rgb):
    """Matrix that shows the star's own light, as it is outside the air, as white. (Balancing for daylight instead turns all sunlit cloud pink: the sun lies below the daylight curve.)"""
    a, b = D.BRAD @ (D.M @ np.array(rgb)), D.BRAD @ (D.M @ np.ones(3)); a /= (D.M @ np.array(rgb))[1]; b /= (D.M @ np.ones(3))[1]
    return np.linalg.inv(D.M) @ np.linalg.inv(D.BRAD) @ np.diag(b / a) @ D.BRAD @ D.M
def key(p): return [float(x) for x in open(p + '.key').read().split()]
def picture(I, card, expo=1.6, fov=60., stars=0., wb=0., glare=1., meter=0., toe=1.12, sat=1.08, seed=4):
    L = I[..., :3]; px = np.degrees(2 * np.tan(np.radians(fov) / 2) / L.shape[1])
    if stars: L = L + D.stars(I, px, seed=seed, gain=stars)
    G = D.spread(L, px, .04 * glare) if glare else L; k = expo / card[0]
    if meter: k = meter * .42 / D.meter(I[..., :3])
    return D.srgb(D.film(D.gamut(G @ (D.balance(wb) if wb else white(card[1:])).T * k), toe=toe, sat=sat))
def veil(I, fov): px = np.degrees(2 * np.tan(np.radians(fov) / 2) / I.shape[1]); return D.spread(I[..., :3], px, .04) @ D.Y
if __name__ == '__main__':
    kv = {k: float(v) for k, v in (a.split('=') for a in sys.argv[3:])}; D.save(picture(D.load(sys.argv[1]), key(sys.argv[1]), **kv), sys.argv[2])
