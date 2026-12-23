"""A sunlit white card at Saturn, with the rings beside it: python3 whitecard.py
Light unit: a white matt card square to the Sun = 1, so a ring value is its reflectance I/F."""
import numpy as np, scene as S, ringmodel as RM
from globe import xyz, screen
from light import film, LUM
def ring_if(system, km, elev_sun, elev_eye, phase, span=300.):
    """I/F (Y) and screen colour of the sheet, sunlit face, averaged over 2 x span km. phase in degrees; must be reachable from the two heights."""
    b, a = np.radians(elev_sun), np.radians(elev_eye); c = (np.cos(np.radians(phase)) - np.sin(a) * np.sin(b)) / (np.cos(a) * np.cos(b)); az = np.arccos(np.clip(c, -1, 1)); s = np.array([np.cos(b), 0, np.sin(b)]); v = np.array([np.cos(a) * np.cos(az), np.cos(a) * np.sin(az), np.sin(a)])
    mus = np.array([v[2] * .98, v[2] * 1.02]); T = S.RingTab(system, s[2], mus); sh = S.unpack(*T.pack)[0]; r = km / system.R_km
    # the place on the ring that is square to the wake axis on average: four longitudes
    o = np.mean([S.ring_light(sh, mus, T.cn, system.power, system.surge, 0, system.par, r * np.cos(q), r * np.sin(q), *v, s, span * 2 / system.R_km, 0.)[1:] for q in np.radians([0, 90, 180, 270])], 0); return o, screen(o[None])[0], np.degrees(np.arccos(np.clip(v @ s, -1, 1)))
def printed(rgb, ev, knee=.45): return np.round(film(np.asarray(rgb, float)[None, None] , ev, knee=knee)[0, 0] * 255).astype(int)
PLACES = dict(C=80000., B1=96000., B3=107000., CD=119500., A=128000.)
if __name__ == '__main__':
    s = RM.saturn(); print('white card: linear 1.000, printed at ev 1.4', printed([1, 1, 1], 1.4))
    for ph, es, ee in ((0.5, 26, 26), (6, 26, 26), (20, 24, 26), (45, 24, 28), (90, 24, 28), (130, 24, 20)):
        for k, km in PLACES.items(): o, c, g = ring_if(s, km, es, ee, ph); print(f'phase {g:5.1f}  {k:3s} I/F {o[1]:.3f}  rgb {np.round(c, 3)}  ev1.4 {printed(c, 1.4)}  ev3 {printed(c, 3.)}')
