"""Edits to the painted maps of planet-giants, passed to globe.bake as `touch`. Written so they can move into giants.paint."""
import numpy as np
from giants import smooth
def saturn(P, c, d, h, o):
    """Stronger, narrower bands (Cassini natural-colour views), a golden equator, a hexagon drawn as a jet with a different haze on each side, and a small dark eye."""
    la = np.degrees(np.arcsin(np.clip(P[:, 2], -1, 1))); lo = np.arctan2(P[:, 1], P[:, 0]); n1, n2, n3 = o['n']
    q = la + .5 * n1.clip(-2, 2) * .35; b = .10 * np.sin(q * .62) + .07 * np.sin(q * 1.31 + 1.) + .05 * np.sin(q * 2.7 + 2.2) + .025 * np.sin(q * 6.1); b *= smooth(abs(la), 3, 12)
    c = c + .55 * b; d = d * (1 + 1.2 * b) + .55 * np.exp(-(la / 9.)**2)
    # hexagon: six almost straight sides at 78 N. rho: polar distance over that of the side
    x = (lo % (np.pi / 3)) - np.pi / 6; side = np.cos(np.pi / 6 * .96) / np.cos(x * .96); R = 12.9 * (1 + (side / np.mean(np.cos(np.pi / 6 * .96) / np.cos(np.linspace(-.5, .5, 99) * np.pi / 3 * .96)) - 1)); rho = (90 - la) / R; n = la > 60
    inn = 1 - smooth(rho, .93, 1.03); jet = np.exp(-((rho - 1.) / .035)**2); out = np.exp(-((rho - 1.09) / .045)**2); rings = np.sin(rho * 34 + .3 * n2) * smooth(rho, .12, .3) * inn; eye = np.exp(-(rho / .115)**4); wall = np.exp(-((rho - .15) / .03)**2)
    d = np.where(n, d + inn * (.42 + .30 * rings) - .45 * jet + .25 * out + 1.6 * eye - .5 * wall, d); c = np.where(n, c - .06 * inn + .10 * jet - .28 * eye + .15 * wall + .05 * rings, c); south = np.exp(-((90 + la) / 1.9)**4); d = d + 1.6 * south; c = c - .28 * south
    return c, np.maximum(d, .02), h
def neptune(P, c, d, h, o):
    """Fainter belts under the haze, sharper white streaks lying along the wind, a brighter south polar cap spot."""
    la = np.degrees(np.arcsin(np.clip(P[:, 2], -1, 1))); n1, n2, n3 = o['n']; q = la + 1.2 * n1.clip(-2, 2); b = .5 * np.sin(q * .21 + .6) + .35 * np.sin(q * .43 + 2.) + .2 * np.sin(q * .9); d = np.clip(d + 1.2 * b + .16 * n1 + .12 * n2, 0, 5.5)
    band = np.exp(-((la + 43) / 5.)**2) + .8 * np.exp(-((la - 30) / 5.)**2) + .7 * np.exp(-((la + 28) / 3.)**2) + .45 * np.exp(-((la + 70) / 2.2)**2); s = smooth(.75 * n1 + .5 * n2 + .35 * n3, .55, 3.1) * band; c = .5 * smooth(c, .02, .9) + .85 * s; return c, d, h * 0
def uranus(P, c, d, h, o):
    """The bright northern cap with its collar at 45 degrees; a whisper of bands; two or three small white clouds."""
    la = np.degrees(np.arcsin(np.clip(P[:, 2], -1, 1))); n1, n2, n3 = o['n']; cap = smooth(la + .6 * n1.clip(-2, 2), 41, 52); b = .16 * np.sin(la * .32) + .10 * np.sin(la * .74 + 1) + .05 * np.sin(la * 1.7); s = smooth(.7 * n1 + .5 * n2 + .3 * n3, 1.7, 2.7) * (np.exp(-((la - 33) / 4.)**2) + .6 * np.exp(-((la + 30) / 4.)**2)); return c + .075 * cap + .03 * np.exp(-((la - 47) / 4.)**2) + .5 * s, np.clip(d + .9 * b - 1.1 * cap, 0, 5.5), h
